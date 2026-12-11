"""SKYLAR tools: what SKYLAR is allowed to do, and the record of what it did.

The registry describes tools, the permission gate decides, and the audit log
remembers. Tools with side effects never run without approval.
"""

from tools.audit import AuditEvent, AuditLog, InMemoryAuditLog, summarise_arguments
from tools.builtin import (
    CreateFileTool,
    ListDirectoryTool,
    ListProposalsTool,
    MemoryAdmin,
    OpenUrlTool,
    ProposedMemory,
    ReadFileTool,
    ReviewMemoryTool,
    RunCommandTool,
    default_tools,
)
from tools.permissions import DEFAULT_APPROVAL_TTL_S, DEFAULT_POLICY, Approval, PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import ApprovalStatus, AuditState, Decision, RiskLevel, ToolSpec
from tools.workspace import Workspace, is_sensitive_path

__version__ = "0.0.0"

__all__ = [
    "DEFAULT_APPROVAL_TTL_S",
    "DEFAULT_POLICY",
    "Approval",
    "ApprovalStatus",
    "AuditEvent",
    "AuditLog",
    "AuditState",
    "CreateFileTool",
    "Decision",
    "InMemoryAuditLog",
    "ListDirectoryTool",
    "ListProposalsTool",
    "MemoryAdmin",
    "OpenUrlTool",
    "PermissionGate",
    "ProposedMemory",
    "ReadFileTool",
    "ReviewMemoryTool",
    "RiskLevel",
    "RunCommandTool",
    "Tool",
    "ToolRegistry",
    "ToolSpec",
    "Workspace",
    "default_tools",
    "is_sensitive_path",
    "summarise_arguments",
]
