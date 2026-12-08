"""Phase 10.8: a run stops at its step, token, time or daily limit, with a reason.

Each test is one of Appendix H's hard stops. The loop and the runner are exercised
against the real research agent and the shipped tools, so a stop happens where it
would in a run rather than in a stand-in. The last tests show the reason is stored
with the run and that the machine's concurrency cap and the day's usage are
reachable through the API the page will read.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Callable, Sequence
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.types import Message
from llm import LLMProvider
from llm.types import Completion, Usage
from skylar_agents.budgets import (
    BudgetStop,
    ConcurrencyLimit,
    ConcurrencyLimiter,
    DailyBudget,
    DailyUsage,
    RunBudget,
    StopReason,
    day_key,
)
from skylar_agents.loop import RunStatus
from skylar_agents.registry import AgentRegistry
from skylar_agents.runner import AgentRunner
from skylar_agents.spec import AgentLimits
from skylar_api.db import Database
from skylar_api.main import create_app
from tools.audit import InMemoryAuditLog
from tools.builtin import default_tools
from tools.permissions import PermissionGate
from tools.registry import ToolRegistry
from tools.workspace import Workspace


class NoFetch:
    """A fetcher no run in these tests should reach."""

    async def fetch(
        self, url: str, *, focus: Sequence[str] = (), max_chars: int | None = None
    ) -> Any:
        del url, focus, max_chars
        raise AssertionError("no page is fetched in these tests")


class MeteredModel:
    """A scripted model that reports what each call cost, and can move the clock."""

    model = "metered-1"

    def __init__(
        self,
        *replies: str,
        tokens: int = 0,
        after: Callable[[], None] | None = None,
    ) -> None:
        self.replies = list(replies)
        self.requests: list[list[Message]] = []
        self._tokens = tokens
        self._after = after

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        del temperature, max_tokens
        self.requests.append(list(messages))
        text = self.replies.pop(0) if self.replies else ""
        if self._after is not None:
            self._after()
        return Completion(
            text=text,
            model=self.model,
            provider="scripted",
            usage=Usage(prompt_tokens=self._tokens),
        )


class IdleProvider(LLMProvider):
    """A model that is never asked anything: the limits route is not a run."""

    name = "fake"

    def __init__(self) -> None:
        super().__init__("fake-1")

    async def complete(self, messages: Sequence[Message], **_: Any) -> Any:
        raise NotImplementedError

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        yield "ok"


def _call(tool: str, **arguments: Any) -> str:
    return json.dumps({"tool": tool, "arguments": arguments})


def _runner(
    tmp_path: Path,
    model: MeteredModel,
    *,
    limits: AgentLimits | None = None,
    budget: RunBudget | None = None,
) -> AgentRunner:
    """The shipped research agent, with a budget the test chose."""
    catalogue = ToolRegistry()
    catalogue.register_all(default_tools(Workspace(tmp_path / "workspace"), NoFetch()))
    definition = AgentRegistry.load(tools=catalogue).get("research")
    return AgentRunner(
        definition,
        tools=catalogue,
        gate=PermissionGate(catalogue, InMemoryAuditLog()),
        llm=model,
        budget=budget or RunBudget(limits or definition.spec.limits),
    )


async def test_a_run_stops_at_its_step_budget_and_names_it(tmp_path: Path) -> None:
    limits = AgentLimits(max_steps=2, max_tokens_per_run=6000, max_runtime_seconds=120)
    model = MeteredModel(*[_call("read_file", path="notes.md") for _ in range(4)])
    run = await _runner(tmp_path, model, limits=limits).run("read my notes")

    assert run.status is RunStatus.BUDGET_STOPPED
    assert run.budget is not None
    assert run.budget.reason is StopReason.STEPS
    assert (run.budget.used, run.budget.limit) == (2, 2)
    # Two steps ran; the third call was never asked for.
    assert len(run.steps) == 2
    assert len(model.requests) == 2
    assert run.budget.message == "The run stopped at the step budget: 2 of 2 steps used"
    assert run.to_dict()["budget"] == {
        "reason": "steps",
        "limit": 2,
        "used": 2,
        "message": "The run stopped at the step budget: 2 of 2 steps used",
    }


async def test_a_run_stops_at_its_token_budget(tmp_path: Path) -> None:
    limits = AgentLimits(max_steps=8, max_tokens_per_run=500, max_runtime_seconds=120)
    model = MeteredModel(*[_call("read_file", path="notes.md") for _ in range(4)], tokens=300)
    run = await _runner(tmp_path, model, limits=limits).run("read my notes")

    assert run.status is RunStatus.BUDGET_STOPPED
    assert run.budget is not None
    assert run.budget.reason is StopReason.TOKENS
    # 300 spent by the first call, 600 after the second; the third was never made.
    assert (run.budget.used, run.budget.limit) == (600, 500)
    assert len(model.requests) == 2


async def test_a_run_stops_at_its_time_budget(tmp_path: Path) -> None:
    now = [0.0]
    budget = RunBudget(
        AgentLimits(max_steps=8, max_tokens_per_run=6000, max_runtime_seconds=120),
        clock=lambda: now[0],
    )
    # The model takes 200 s to answer; the next question is never asked.
    model = MeteredModel(
        *[_call("read_file", path="notes.md") for _ in range(3)],
        after=lambda: now.__setitem__(0, now[0] + 200.0),
    )
    run = await _runner(tmp_path, model, budget=budget).run("read my notes")

    assert run.status is RunStatus.BUDGET_STOPPED
    assert run.budget is not None
    assert run.budget.reason is StopReason.SECONDS
    assert run.budget.used == 200.0
    assert run.budget.limit == 120
    assert len(model.requests) == 1


async def test_a_full_daily_token_budget_stops_a_run_before_it_starts(
    tmp_path: Path,
) -> None:
    budget = RunBudget(
        AgentLimits(max_steps=8, max_tokens_per_run=6000, max_runtime_seconds=120),
        daily=DailyBudget(max_tokens=1000, max_runs=10),
        used_today=DailyUsage(day="2026-12-08", runs=3, tokens=1000),
    )
    model = MeteredModel('{"answer": "should never be asked"}')
    run = await _runner(tmp_path, model, budget=budget).run("read my notes")

    assert run.status is RunStatus.BUDGET_STOPPED
    assert run.budget is not None
    assert run.budget.reason is StopReason.DAILY_TOKENS
    assert model.requests == []
    assert "daily token budget" in run.budget.message


async def test_a_full_daily_run_limit_stops_a_run_before_it_starts(tmp_path: Path) -> None:
    budget = RunBudget(
        AgentLimits(),
        daily=DailyBudget(max_tokens=1000, max_runs=10),
        used_today=DailyUsage(day="2026-12-08", runs=10, tokens=0),
    )
    model = MeteredModel('{"answer": "should never be asked"}')
    run = await _runner(tmp_path, model, budget=budget).run("read my notes")

    assert run.status is RunStatus.BUDGET_STOPPED
    assert run.budget is not None
    assert run.budget.reason is StopReason.DAILY_RUNS
    assert model.requests == []


async def test_a_run_stops_when_the_days_tokens_run_out(tmp_path: Path) -> None:
    budget = RunBudget(
        AgentLimits(max_steps=8, max_tokens_per_run=6000, max_runtime_seconds=120),
        daily=DailyBudget(max_tokens=1000, max_runs=10),
        used_today=DailyUsage(day="2026-12-08", runs=3, tokens=900),
    )
    model = MeteredModel(*[_call("read_file", path="notes.md") for _ in range(3)], tokens=200)
    run = await _runner(tmp_path, model, budget=budget).run("read my notes")

    assert run.status is RunStatus.BUDGET_STOPPED
    assert run.budget is not None
    assert run.budget.reason is StopReason.DAILY_TOKENS
    # 900 already used, 200 more from this run: over the day's 1000.
    assert (run.budget.used, run.budget.limit) == (1100, 1000)


async def test_a_budget_does_not_throw_away_an_answer_already_given(tmp_path: Path) -> None:
    """A turn that produced the answer is the answer, even past the token budget."""
    limits = AgentLimits(max_steps=8, max_tokens_per_run=256, max_runtime_seconds=120)
    model = MeteredModel('{"answer": "The notes say four things."}', tokens=400)
    run = await _runner(tmp_path, model, limits=limits).run("read my notes")

    assert run.status is RunStatus.ANSWERED
    assert run.answer == "The notes say four things."
    assert run.budget is None


def test_the_limiter_keeps_two_runs_and_refuses_the_third() -> None:
    limiter = ConcurrencyLimiter(2)
    assert limiter.max_concurrent == 2
    assert limiter.try_start("a") and limiter.try_start("b")
    assert limiter.active == 2 and limiter.full
    assert limiter.running == ("a", "b")
    # Already holding a slot, and no room for another.
    assert not limiter.try_start("a")
    assert not limiter.try_start("c")

    assert limiter.finish("a")
    assert not limiter.full and limiter.running == ("b",)
    assert limiter.try_start("c")
    assert not limiter.finish("missing")

    with pytest.raises(ConcurrencyLimit, match="2 runs are already running"), limiter.hold("d"):
        raise AssertionError("no block runs when every slot is taken")
    assert limiter.running == ("b", "c")


def test_a_slot_is_given_back_however_the_run_ends() -> None:
    limiter = ConcurrencyLimiter(2)
    with limiter.hold("a"):
        assert list(limiter.running) == ["a"]
    assert list(limiter.running) == []

    with pytest.raises(RuntimeError, match="boom"), limiter.hold("b"):
        raise RuntimeError("boom")
    assert list(limiter.running) == []
    assert limiter.try_start("b")


def test_the_day_is_counted_in_utc() -> None:
    assert day_key(datetime(2026, 12, 8, 23, 59, tzinfo=UTC)) == "2026-12-08"
    ahead = timezone(timedelta(hours=5))
    assert day_key(datetime(2026, 12, 9, 3, 0, tzinfo=ahead)) == "2026-12-08"


def test_a_budget_stop_is_recorded_on_the_run(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))

    async def scenario() -> str:
        database = Database(settings.db_url)
        try:
            run = await database.create_run(agent="research")
            stop = BudgetStop(StopReason.TOKENS, 6000, 6100)
            finished = await database.finish_run(
                run.id,
                status="budget_stopped",
                tokens_in=6000,
                tokens_out=100,
                errors=(stop.message,),
            )
            assert finished is not None
            assert finished.status == "budget_stopped"
            assert finished.errors == (
                "The run stopped at the token budget: 6100 of 6000 tokens used",
            )
            usage = await database.usage_on(day_key())
            assert (usage.runs, usage.tokens) == (1, 6100)
            assert usage.day == day_key()
            return run.id
        finally:
            await database.dispose()

    asyncio.run(scenario())


def test_the_limits_route_reports_the_machines_room(settings_factory: Any) -> None:
    settings = settings_factory(agent_tokens_per_day=1000, agent_runs_per_day=10)
    asyncio.run(prepare_database(settings.db_url))

    async def seed() -> None:
        database = Database(settings.db_url)
        try:
            run = await database.create_run(agent="document")
            await database.finish_run(run.id, status="completed", tokens_in=10, tokens_out=5)
        finally:
            await database.dispose()

    asyncio.run(seed())
    client = TestClient(create_app(settings, provider=IdleProvider()), headers=AUTH)

    body = client.get("/api/runs/limits").json()
    assert body["limits"] == {
        "max_concurrent": 2,
        "max_tokens_per_day": 1000,
        "max_runs_per_day": 10,
    }
    assert body["used"] == {"day": day_key(), "runs": 1, "tokens": 15, "running": 0}
    assert body["full"] is False

    assert (
        TestClient(create_app(settings, provider=IdleProvider()))
        .get("/api/runs/limits")
        .status_code
        == 401
    )


def test_the_daily_and_concurrency_defaults_are_the_documented_ones() -> None:
    defaults = Settings()
    assert defaults.max_concurrent_runs == 2
    assert (defaults.agent_tokens_per_day, defaults.agent_runs_per_day) == (150_000, 50)
    chosen = Settings.from_env(
        {
            "SKYLAR_MAX_CONCURRENT_RUNS": "3",
            "SKYLAR_AGENT_TOKENS_PER_DAY": "9000",
            "SKYLAR_AGENT_RUNS_PER_DAY": "7",
        }
    )
    assert (chosen.max_concurrent_runs, chosen.agent_tokens_per_day) == (3, 9000)
    assert chosen.agent_runs_per_day == 7
