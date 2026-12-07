"""Phase 10.6: one agent run as a record, so a slow or stopped run is explainable.

A run is what happens between a task being picked up and its result being written:
which agent ran, how many tool steps and model turns it took, the tokens and money
it spent, how long the first token took, the tools it used, the memories it read and
wrote, and every error on the way. The vocabulary is the life cycle in Section 12.4;
the table and the conditional finish are `skylar_api.db`'s job, as with the board.

`waiting_approval` is a run being held for a person. It is still active, so it can
still be finished, and it is the one status that says why a run has not moved. A
finish is written once and only while the run is active, so a late result cannot
rewrite a run that already ended. `completed` is the only ending that means the
agent answered; `failed`, `stopped` and `budget_stopped` each say why it did not.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from core.errors import ValidationError

__all__ = [
    "ACTIVE_STATUSES",
    "BUDGET_STOPPED",
    "COMPLETED",
    "FAILED",
    "FINAL_STATUSES",
    "RUNNING",
    "STATUSES",
    "STOPPED",
    "WAITING_APPROVAL",
    "Run",
    "check_final_status",
]

RUNNING = "running"
WAITING_APPROVAL = "waiting_approval"
COMPLETED = "completed"
FAILED = "failed"
STOPPED = "stopped"
# A limit (10.8) ended the run rather than a failure or a person.
BUDGET_STOPPED = "budget_stopped"

STATUSES = (RUNNING, WAITING_APPROVAL, COMPLETED, FAILED, STOPPED, BUDGET_STOPPED)
# A run in one of these has not ended yet, so its record may still be finished.
ACTIVE_STATUSES = (RUNNING, WAITING_APPROVAL)
FINAL_STATUSES = (COMPLETED, FAILED, STOPPED, BUDGET_STOPPED)


@dataclass(frozen=True, slots=True)
class Run:
    """One run as it is stored: what it used, and how it ended."""

    id: str
    agent: str
    task_id: str | None = None
    status: str = RUNNING
    # Tool steps the loop took, and model calls it made. ADR-016 keeps turns
    # beside steps because a model can answer twice as often as it acts.
    steps: int = 0
    turns: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    # Time to the first token, in milliseconds; 0 means it never produced one.
    ttft_ms: int = 0
    # Tool name to call count, in the order the tools were first used.
    tools: dict[str, int] = field(default_factory=dict)
    memory_read: tuple[str, ...] = ()
    memory_written: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    started_at: datetime | None = None
    finished_at: datetime | None = None

    @property
    def total_tokens(self) -> int:
        return self.tokens_in + self.tokens_out

    def to_dict(self) -> dict[str, Any]:
        """The JSON the runs list and the page read; no internal columns."""
        return {
            "id": self.id,
            "agent": self.agent,
            "task_id": self.task_id or "",
            "status": self.status,
            "steps": self.steps,
            "turns": self.turns,
            "tokens_in": self.tokens_in,
            "tokens_out": self.tokens_out,
            "total_tokens": self.total_tokens,
            "cost_usd": round(self.cost_usd, 6),
            "ttft_ms": self.ttft_ms,
            "tools": dict(self.tools),
            "memory_read": list(self.memory_read),
            "memory_written": list(self.memory_written),
            "errors": list(self.errors),
            "started_at": _iso(self.started_at),
            "finished_at": _iso(self.finished_at),
        }


def check_final_status(status: str) -> str:
    """The status may end a run, and only a final one may be written as the outcome."""
    if status not in FINAL_STATUSES:
        raise ValidationError(f"a run ends as {', '.join(FINAL_STATUSES)}, not {status!r}")
    return status


def _iso(value: datetime | None) -> str:
    return value.isoformat() if value else ""
