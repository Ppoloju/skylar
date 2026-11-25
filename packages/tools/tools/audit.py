"""An append-only record of every tool call and every decision about it.

Nothing here deletes or edits an event. Phase 4 writes the same records to
`audit_events`; keeping the interface this small means the gate never needs to
know whether it is talking to memory or a database.

An input summary is redacted before it is stored: a call may carry a token or a
password, and an audit log is exactly the wrong place for one.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime
from typing import Any, Protocol
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from core.logging import redact
from core.types import utc_now
from tools.types import AuditState

__all__ = ["AuditEvent", "AuditLog", "InMemoryAuditLog", "summarise_arguments"]


def summarise_arguments(arguments: Mapping[str, Any], *, limit: int = 200) -> str:
    """One short, redacted line describing the arguments: reviewable, never secret."""
    masked = redact(dict(arguments))
    text = json.dumps(masked, sort_keys=True, ensure_ascii=False, default=str)
    return text if len(text) <= limit else f"{text[: limit - 3]}..."


class AuditEvent(BaseModel):
    """One thing that happened to one tool call."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(default_factory=lambda: uuid4().hex)
    run_id: str = ""
    tool: str
    inputs_summary: str = ""
    state: AuditState
    # "policy", "user", "expiry", "gate" or a person's id, so a decision can be explained.
    decided_by: str = ""
    created_at: datetime = Field(default_factory=utc_now)


class AuditLog(Protocol):
    """What the gate needs. `skylar_api.db` writes the same records to `audit_events`."""

    def record(
        self,
        *,
        tool: str,
        state: AuditState,
        run_id: str = "",
        inputs_summary: str = "",
        decided_by: str = "",
    ) -> AuditEvent: ...

    @property
    def events(self) -> tuple[AuditEvent, ...]: ...


class InMemoryAuditLog:
    """Append-only, for tests and single-process use. Events come back in order."""

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def record(
        self,
        *,
        tool: str,
        state: AuditState,
        run_id: str = "",
        inputs_summary: str = "",
        decided_by: str = "",
    ) -> AuditEvent:
        event = AuditEvent(
            tool=tool,
            state=state,
            run_id=run_id,
            inputs_summary=inputs_summary,
            decided_by=decided_by,
        )
        self._events.append(event)
        return event

    @property
    def events(self) -> tuple[AuditEvent, ...]:
        return tuple(self._events)

    def for_tool(self, tool: str) -> tuple[AuditEvent, ...]:
        return tuple(event for event in self._events if event.tool == tool)

    def states(self, tool: str) -> tuple[AuditState, ...]:
        return tuple(event.state for event in self._events if event.tool == tool)

    def __len__(self) -> int:
        return len(self._events)
