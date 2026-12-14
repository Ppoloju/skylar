"""The vocabulary of the tool layer: how risky a tool is, what the gate decides, how a call ends.

Kept apart from the registry and the gate so every module, the API and the UI in
Phase 5 can share these names without importing an implementation.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ApprovalStatus",
    "AuditState",
    "Decision",
    "Origin",
    "RiskLevel",
    "ToolSpec",
    "ToolTaint",
]


class RiskLevel(StrEnum):
    """What a tool could cost you. A tool declares exactly one."""

    READ = "read"
    WRITE = "write"
    EXTERNAL = "external"
    DESTRUCTIVE = "destructive"


class ToolTaint(StrEnum):
    """What a tool's output means to the run that holds it.

    The harmless case is `none`. `private` is data about the person, `untrusted`
    is text this app did not write (a page, a fetched document) and `outbound` is
    a tool that can send something away. A run that holds private and untrusted
    text at once may not use an outbound tool: that is the lethal trio, refused by
    the agent loop before the call runs.
    """

    NONE = "none"
    PRIVATE = "private"
    UNTRUSTED = "untrusted"
    OUTBOUND = "outbound"


class Origin(StrEnum):
    """Where the question that started this run came from.

    Hardening task 19: typed text is a person at the keyboard. Voice is heard
    words, and a spoken command does not prove who spoke. So a voice run may
    never let a call above read level run without a confirm on screen.
    """

    TYPED = "typed"
    VOICE = "voice"


class Decision(StrEnum):
    """What the permission gate does with a call at that risk level."""

    AUTO = "auto"
    ASK = "ask"
    DENY = "deny"


class AuditState(StrEnum):
    """Every step a tool call passes through, as stored in the audit log."""

    SUGGESTED = "suggested"
    APPROVED = "approved"
    DENIED = "denied"
    ATTEMPTED = "attempted"
    COMPLETED = "completed"
    FAILED = "failed"


class ApprovalStatus(StrEnum):
    """The life of one approval request. Expiry counts as a denial."""

    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"
    EXPIRED = "expired"
    USED = "used"


class ToolSpec(BaseModel):
    """What a model and the UI are told about a tool, with no way to run it."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    description: str
    risk: RiskLevel
    input_schema: dict[str, Any] = Field(default_factory=dict)
