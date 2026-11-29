"""The vocabulary of the tool layer: how risky a tool is, what the gate decides, how a call ends.

Kept apart from the registry and the gate so every module, the API and the UI in
Phase 5 can share these names without importing an implementation.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["ApprovalStatus", "AuditState", "Decision", "RiskLevel", "ToolSpec"]


class RiskLevel(StrEnum):
    """What a tool could cost you. A tool declares exactly one."""

    READ = "read"
    WRITE = "write"
    EXTERNAL = "external"
    DESTRUCTIVE = "destructive"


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
