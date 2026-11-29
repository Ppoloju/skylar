"""The shared vocabulary: messages, conversations, tool calls, tasks.

Pydantic models, so they validate their own shape and serialize to JSON for the
API without a second definition. They are frozen: an edit creates a new object,
which keeps history and logs honest.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "Conversation",
    "Message",
    "Role",
    "Task",
    "TaskStatus",
    "ToolCall",
    "ToolResult",
    "utc_now",
]

Role = Literal["system", "user", "assistant", "tool"]
TaskStatus = Literal["pending", "in_progress", "blocked", "done", "failed"]


def utc_now() -> datetime:
    """Time-zone-aware UTC, so stored times never depend on the machine's clock zone."""
    return datetime.now(UTC)


def _new_id() -> str:
    return uuid4().hex


class Message(BaseModel):
    """One turn in a conversation."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: int | None = None
    conversation_id: str = "default"
    role: Role
    content: str
    model: str = ""
    created_at: datetime = Field(default_factory=utc_now)


class Conversation(BaseModel):
    """A named thread of messages."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(default_factory=_new_id)
    title: str = ""
    messages: tuple[Message, ...] = ()
    created_at: datetime = Field(default_factory=utc_now)


class ToolCall(BaseModel):
    """A model asking for a tool. Nothing runs until the permission gate agrees."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(default_factory=_new_id)
    tool: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=utc_now)


class ToolResult(BaseModel):
    """What came back from a tool, successful or not."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    call_id: str
    ok: bool
    output: str = ""
    error: str = ""


class Task(BaseModel):
    """One unit of work on the task board."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(default_factory=_new_id)
    title: str
    status: TaskStatus = "pending"
    assigned_agent: str = ""
    created_by: str = "user"
    parent_task: str | None = None
    result_summary: str = ""
    created_at: datetime = Field(default_factory=utc_now)
