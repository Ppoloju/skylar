"""The task board's vocabulary and the rules an assignment must pass.

Phase 10.4. A task is one row the coordinator, the user or an agent puts on the
board for one agent: what needs doing, who does it, who asked for it and, for a
subtask, which task it belongs under. The row is the whole record — agents never
talk to each other, so this board and the audit log are the only places their work
meets.

Two rules are checked here rather than in the database. `created_by` is the user,
the coordinator, or an agent that was actually loaded. And an agent that creates
work may only assign it to an agent named in its own `can_delegate_to`, so an
agent cannot invent a helper by writing a row.

The states are the ones Appendix H lists. `checked_out` is only ever set with a
run id, and a run that holds the task is the only one that may finish it; that
lock is one conditional `UPDATE`, which is `skylar_api.db`'s job.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from core.errors import ValidationError
from skylar_agents.registry import AgentRegistry

__all__ = [
    "CREATORS",
    "FINAL_STATUSES",
    "MAX_DEPTH",
    "STATUSES",
    "Task",
    "check_assignment",
    "check_creator",
]

# `checked_out` means a run holds the task; the other four are the whole life.
STATUSES = ("open", "checked_out", "done", "failed", "stopped")
FINAL_STATUSES = ("done", "failed", "stopped")

# A task, its subtask, and nothing deeper: two levels keeps a request traceable
# without turning the board into a plan tree.
MAX_DEPTH = 2

# Who may put work on the board without being an agent.
CREATORS = ("user", "coordinator")


@dataclass(frozen=True, slots=True)
class Task:
    """One task as it is stored, with the run holding it while it is checked out."""

    id: str
    title: str
    assigned_agent: str
    created_by: str
    status: str
    status_version: int
    description: str = ""
    parent_task: str | None = None
    result_summary: str = ""
    memory_refs: tuple[str, ...] = ()
    checked_out_by_run: str = ""
    locked_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def to_dict(self) -> dict[str, Any]:
        """The JSON the page and the coordinator read; no internal columns."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "assigned_agent": self.assigned_agent,
            "created_by": self.created_by,
            "parent_task": self.parent_task,
            "status": self.status,
            "result_summary": self.result_summary,
            "memory_refs": list(self.memory_refs),
            "checked_out_by_run": self.checked_out_by_run,
            "locked_at": _iso(self.locked_at),
            "status_version": self.status_version,
            "created_at": _iso(self.created_at),
            "updated_at": _iso(self.updated_at),
        }


def check_creator(created_by: str, agents: AgentRegistry) -> None:
    """The user, the coordinator, or an agent that was loaded — nothing invented."""
    if created_by in CREATORS or created_by in agents:
        return
    listed = ", ".join(agents.names()) or "none"
    raise ValidationError(
        f"unknown creator {created_by!r}; use user, coordinator or a loaded agent: {listed}"
    )


def check_assignment(assigned_agent: str, created_by: str, agents: AgentRegistry) -> None:
    """The agent exists, and an agent creator may only pass work down its own list."""
    if assigned_agent not in agents:
        listed = ", ".join(agents.names()) or "none"
        raise ValidationError(f"unknown agent {assigned_agent!r}; loaded: {listed}")
    if created_by in CREATORS:
        return
    allowed = agents.get(created_by).spec.can_delegate_to
    if assigned_agent not in allowed:
        listed = ", ".join(allowed) or "none"
        raise ValidationError(
            f"{created_by} may not assign work to {assigned_agent!r}; can_delegate_to: {listed}"
        )


def _iso(value: datetime | None) -> str:
    return value.isoformat() if value else ""
