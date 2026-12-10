"""Phase 10.8: the limits that stop a run before it costs this machine too much.

Appendix H's hard stops, as one checked object. A run's own file already says how
many steps, tokens and seconds it may use (10.1's `limits`); this module turns
those numbers into a `RunBudget` the loop asks before every model call and every
tool call, so a runaway agent ends with a reason instead of an afternoon.

Two limits sit outside the file, because they belong to the machine and the day
rather than to one agent: the daily token and run caps, which `DailyBudget`
checks against what today's runs already used, and the concurrency cap, which
`ConcurrencyLimiter` keeps in memory because it is one machine's two cores.

A stop is a value, not an exception: `BudgetStop` names the limit, the number
allowed and the number used, and its `message` is the line the person reads.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from core.errors import SkylarError, ValidationError
from skylar_agents.spec import AgentLimits

__all__ = [
    "DEFAULT_MAX_CONCURRENT_RUNS",
    "BudgetStop",
    "ConcurrencyLimit",
    "ConcurrencyLimiter",
    "DailyBudget",
    "DailyUsage",
    "RunBudget",
    "StopReason",
    "day_key",
]

# Appendix H's risk table: two runs at once is what this laptop can carry.
DEFAULT_MAX_CONCURRENT_RUNS = 2


class StopReason(StrEnum):
    """Which limit ended a run. Stored beside the run so it is explainable."""

    STEPS = "steps"
    TOKENS = "tokens"
    SECONDS = "seconds"
    DAILY_TOKENS = "daily_tokens"
    DAILY_RUNS = "daily_runs"


_TITLES: dict[StopReason, str] = {
    StopReason.STEPS: "step budget",
    StopReason.TOKENS: "token budget",
    StopReason.SECONDS: "time budget",
    StopReason.DAILY_TOKENS: "daily token budget",
    StopReason.DAILY_RUNS: "daily run limit",
}

_UNITS: dict[StopReason, tuple[str, str]] = {
    StopReason.STEPS: ("step", "steps"),
    StopReason.TOKENS: ("token", "tokens"),
    StopReason.SECONDS: ("second", "seconds"),
    StopReason.DAILY_TOKENS: ("token", "tokens"),
    StopReason.DAILY_RUNS: ("run", "runs"),
}


def _number(value: float) -> str:
    """`8`, not `8.0`, for the counts a person reads."""
    return str(int(value)) if float(value).is_integer() else str(round(value, 1))


@dataclass(frozen=True, slots=True)
class BudgetStop:
    """One limit that was reached: which, how much was allowed, how much was used."""

    reason: StopReason
    limit: float
    used: float

    @property
    def message(self) -> str:
        """The sentence the page shows and the run record keeps."""
        singular, plural = _UNITS[self.reason]
        unit = singular if self.limit == 1 else plural
        return (
            f"The run stopped at the {_TITLES[self.reason]}: "
            f"{_number(self.used)} of {_number(self.limit)} {unit} used"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "reason": self.reason.value,
            "limit": self.limit,
            "used": self.used,
            "message": self.message,
        }


def day_key(at: datetime | None = None) -> str:
    """The UTC day a budget belongs to, so a travelling laptop keeps one day."""
    moment = at or datetime.now(UTC)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC).strftime("%Y-%m-%d")


@dataclass(frozen=True, slots=True)
class DailyUsage:
    """What today's runs already used, before the run being checked.

    Counted from the `runs` table rather than a counter in memory, so a restart
    does not hand the day a fresh budget. A run in flight counts towards the run
    cap before its tokens are known, which is what a cap should see.
    """

    day: str = ""
    runs: int = 0
    tokens: int = 0


@dataclass(frozen=True, slots=True)
class DailyBudget:
    """The machine's cap on a day: how many runs and how many tokens."""

    max_tokens: int
    max_runs: int

    def __post_init__(self) -> None:
        if self.max_tokens < 1:
            raise ValidationError("a daily token budget needs at least one token")
        if self.max_runs < 1:
            raise ValidationError("a daily run limit needs at least one run")

    def check(self, usage: DailyUsage) -> BudgetStop | None:
        """Why no new run may start today, or None while there is room."""
        if usage.runs >= self.max_runs:
            return BudgetStop(StopReason.DAILY_RUNS, self.max_runs, usage.runs)
        if usage.tokens >= self.max_tokens:
            return BudgetStop(StopReason.DAILY_TOKENS, self.max_tokens, usage.tokens)
        return None


class RunBudget:
    """One run's allowance: its own steps, tokens and seconds, plus today's room.

    Call `spend` with what a turn cost and `check` before the next one; the first
    limit reached is kept, so a run that stopped for tokens cannot later claim it
    stopped for time. A run that never calls `spend` is unbudgeted by nature, so
    the loop only asks about steps, tokens and the clock it was given.
    """

    def __init__(
        self,
        limits: AgentLimits,
        *,
        daily: DailyBudget | None = None,
        used_today: DailyUsage | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.limits = limits
        self.daily = daily
        self.used_today = used_today or DailyUsage(day=day_key())
        self._clock = clock
        self._started = clock()
        self.steps = 0
        self.tokens = 0
        # A provider that reports prompt and completion tokens separately lets the
        # run record keep the split; `tokens` stays the total either way.
        self.tokens_in = 0
        self.tokens_out = 0
        # What the run has cost so far; a local model reports zero, and the run
        # record keeps the number the provider reported (Phase 10.11).
        self.cost_usd = 0.0
        self._stop: BudgetStop | None = None

    @property
    def max_steps(self) -> int:
        return self.limits.max_steps

    @property
    def elapsed_s(self) -> float:
        """Seconds since the budget was made, never negative on a jumping clock."""
        return max(self._clock() - self._started, 0.0)

    @property
    def day_tokens(self) -> int:
        """Today's total including what this run has spent so far."""
        return self.used_today.tokens + self.tokens

    @property
    def stop(self) -> BudgetStop | None:
        """The limit that ended this run, once one has."""
        return self._stop

    def spend(
        self,
        *,
        tokens: int = 0,
        steps: int = 0,
        tokens_in: int = 0,
        tokens_out: int = 0,
        cost_usd: float = 0.0,
    ) -> BudgetStop | None:
        """Record what one turn cost and report the limit it reached, if any.

        `tokens` is a total for a caller that has only that; a provider reporting
        prompt and completion tokens separately passes `tokens_in`/`tokens_out`,
        which the run record keeps (Phase 10.9). Both add up to the same total.
        `cost_usd` is what the provider said the call cost, so the run's own cost
        is the sum of its calls rather than a guess at a price table.
        """
        spent_in = max(tokens_in, 0)
        spent_out = max(tokens_out, 0)
        self.tokens += max(tokens, 0) + spent_in + spent_out
        self.tokens_in += spent_in
        self.tokens_out += spent_out
        self.cost_usd += max(cost_usd, 0.0)
        self.steps += max(steps, 0)
        return self.check()

    def check(self) -> BudgetStop | None:
        """The reason this run may not continue, or None while it may.

        The daily caps come first: a day that has no room at all is a reason not
        to start, before a single step has been counted.
        """
        if self._stop is not None:
            return self._stop
        stop = self._over()
        if stop is not None:
            self._stop = stop
        return stop

    def _over(self) -> BudgetStop | None:
        limits = self.limits
        if self.daily is not None:
            started = self.daily.check(self.used_today)
            if started is not None:
                return started
        if self.steps >= limits.max_steps:
            return BudgetStop(StopReason.STEPS, limits.max_steps, self.steps)
        if self.tokens >= limits.max_tokens_per_run:
            return BudgetStop(StopReason.TOKENS, limits.max_tokens_per_run, self.tokens)
        if self.elapsed_s >= limits.max_runtime_seconds:
            return BudgetStop(
                StopReason.SECONDS, limits.max_runtime_seconds, round(self.elapsed_s, 1)
            )
        if self.daily is not None and self.day_tokens >= self.daily.max_tokens:
            return BudgetStop(StopReason.DAILY_TOKENS, self.daily.max_tokens, self.day_tokens)
        return None


class ConcurrencyLimit(SkylarError):
    """Every slot is taken, so this run may not start yet."""

    def __init__(self, message: str, *, limit: int, running: Sequence[str] = ()) -> None:
        super().__init__(message)
        self.limit = limit
        self.running = tuple(running)


class ConcurrencyLimiter:
    """At most `max_concurrent` runs at once, held by run id.

    In memory on purpose: it describes this process's work on this machine, and a
    run cannot outlive a restart anyway. `try_start` answers instead of waiting,
    so a caller chooses between refusing and queueing; `hold` refuses before the
    work starts, and gives the slot back however the block ends.
    """

    def __init__(self, max_concurrent: int = DEFAULT_MAX_CONCURRENT_RUNS) -> None:
        if max_concurrent < 1:
            raise ValidationError("the run limit needs room for at least one run")
        self._max = max_concurrent
        self._running: list[str] = []

    @property
    def max_concurrent(self) -> int:
        return self._max

    @property
    def active(self) -> int:
        return len(self._running)

    @property
    def running(self) -> tuple[str, ...]:
        """The run ids holding a slot, oldest first."""
        return tuple(self._running)

    @property
    def full(self) -> bool:
        return len(self._running) >= self._max

    def try_start(self, run_id: str) -> bool:
        """Take a slot for this run; False when it has one or there is none left."""
        asked = run_id.strip()
        if not asked:
            raise ValidationError("a run needs an id to take a slot")
        if asked in self._running or self.full:
            return False
        self._running.append(asked)
        return True

    def finish(self, run_id: str) -> bool:
        """Give the slot back; False when this run never held one."""
        try:
            self._running.remove(run_id.strip())
        except ValueError:
            return False
        return True

    @contextmanager
    def hold(self, run_id: str) -> Iterator[None]:
        """Hold a slot for the block, or refuse before any of it runs."""
        if not self.try_start(run_id):
            raise ConcurrencyLimit(
                f"{self._max} runs are already running ({', '.join(self._running)})",
                limit=self._max,
                running=self._running,
            )
        try:
            yield
        finally:
            self.finish(run_id)
