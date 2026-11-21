"""SKYLAR tools: what SKYLAR is allowed to do, and the record of what it did.

The registry describes tools, the permission gate decides, and the audit log
remembers. Tools with side effects never run without approval.
"""

from tools.audit import AuditEvent, AuditLog, InMemoryAuditLog, summarise_arguments
from tools.permissions import DEFAULT_APPROVAL_TTL_S, DEFAULT_POLICY, Approval, PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import ApprovalStatus, AuditState, Decision, RiskLevel, ToolSpec

__version__ = "0.0.0"

__all__ = [
    "DEFAULT_APPROVAL_TTL_S",
    "DEFAULT_POLICY",
    "Approval",
    "ApprovalStatus",
    "AuditEvent",
    "AuditLog",
    "AuditState",
    "Decision",
    "InMemoryAuditLog",
    "PermissionGate",
    "RiskLevel",
    "Tool",
    "ToolRegistry",
    "ToolSpec",
    "summarise_arguments",
]
