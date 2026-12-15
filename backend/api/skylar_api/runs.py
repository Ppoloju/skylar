"""One cancellation handle per running chat turn, for the Stop button.

The contract in `idea/` says every run gets a `run_id` and one
handle, and that handle is the only way to stop it. A stop is a request, not a
kill: the chat loop notices the flag between tokens, saves the text already
shown, and closes the stream with `{"stopped": true}`.

Runs are in memory on purpose. They belong to one process and one user, and an
answer cannot outlive a restart anyway.

Hardening task 22 adds the kill switch: one switch for the whole process. When
it is on, every open run gets its stop flag, and every route that starts an
agent, a chat turn or microphone work refuses until a person releases it.
"""

from __future__ import annotations

import asyncio

__all__ = ["KillSwitch", "RunRegistry"]


class RunRegistry:
    """The live runs, keyed by `run_id`, each with a stop flag."""

    def __init__(self) -> None:
        self._open: dict[str, asyncio.Event] = {}

    def open(self, run_id: str) -> asyncio.Event:
        """Register a run and return the flag its loop should check."""
        flag = asyncio.Event()
        self._open[run_id] = flag
        return flag

    def close(self, run_id: str) -> None:
        """Forget a run once its response is finished, however it ended."""
        self._open.pop(run_id, None)

    def stop(self, run_id: str) -> bool:
        """Ask one run to stop; `False` means it had already finished."""
        flag = self._open.get(run_id)
        if flag is None:
            return False
        flag.set()
        return True

    def stop_all(self) -> int:
        """Ask every open run to stop; returns how many were still running."""
        for flag in self._open.values():
            flag.set()
        return len(self._open)


class KillSwitch:
    """The process-wide stop: on means no new work starts and all runs stop."""

    def __init__(self) -> None:
        self._halted = False

    @property
    def halted(self) -> bool:
        """Whether the switch is on."""
        return self._halted

    def engage(self, runs: RunRegistry) -> int:
        """Turn the switch on, stop every open run, and say how many there were."""
        self._halted = True
        return runs.stop_all()

    def release(self) -> None:
        """Turn the switch off so the app can start new work again."""
        self._halted = False
