"""What every provider returns, in one shape, whatever the vendor calls it."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

__all__ = ["Completion", "ToolCallRequest", "Usage"]


@dataclass(frozen=True, slots=True)
class Usage:
    """Token counts and money for one call. Local models cost nothing."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


@dataclass(frozen=True, slots=True)
class ToolCallRequest:
    """A tool the model asked for in its own protocol. The gate still decides."""

    name: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Completion:
    """A finished answer plus the bookkeeping the router and budget need."""

    text: str
    model: str
    provider: str
    usage: Usage = field(default_factory=Usage)
    finish_reason: str = "stop"
    # Only a provider with a native tool protocol fills this in; the loop then
    # follows the model's own call instead of parsing JSON out of prose.
    tool_calls: tuple[ToolCallRequest, ...] = ()
