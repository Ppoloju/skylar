"""SKYLAR core: config, logging, errors and domain types.

Implemented in Phase 3. See ``idea/02-architecture.md``.
"""

from core.config import PROJECT_ROOT, Settings, load_env_file
from core.errors import (
    ConfigError,
    PermissionDenied,
    ProviderError,
    Result,
    SkylarError,
    ToolError,
    ValidationError,
)
from core.types import Conversation, Message, Task, ToolCall, ToolResult

__version__ = "0.0.0"

__all__ = [
    "PROJECT_ROOT",
    "ConfigError",
    "Conversation",
    "Message",
    "PermissionDenied",
    "ProviderError",
    "Result",
    "Settings",
    "SkylarError",
    "Task",
    "ToolCall",
    "ToolError",
    "ToolResult",
    "ValidationError",
    "load_env_file",
]
