"""SKYLAR core: config, logging, errors, domain types, prompts and untrusted text.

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
from core.prompts import PROMPTS_DIR, load_prompt
from core.types import Conversation, Message, Task, ToolCall, ToolResult
from core.untrusted import UntrustedText

__version__ = "0.0.0"

__all__ = [
    "PROJECT_ROOT",
    "PROMPTS_DIR",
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
    "UntrustedText",
    "ValidationError",
    "load_env_file",
    "load_prompt",
]
