"""The small set of errors SKYLAR raises on purpose, plus a `Result` for callers.

Everything downstream of the core (providers, tools, memory) uses these types so
the API and the UI can tell "the model is down" apart from "the user said no"
without reading error strings.
"""

from __future__ import annotations

from dataclasses import dataclass, field

__all__ = [
    "ConfigError",
    "PermissionDenied",
    "ProviderError",
    "Result",
    "SkylarError",
    "ToolError",
    "ValidationError",
]


class SkylarError(Exception):
    """Base class for every error SKYLAR raises itself."""


class ConfigError(SkylarError):
    """A setting is missing or invalid; the message names the variable to fix."""


class ProviderError(SkylarError):
    """A model provider failed: connection, timeout, bad response or refusal."""

    def __init__(self, message: str, *, provider: str = "", retryable: bool = False) -> None:
        super().__init__(message)
        self.provider = provider
        # The router retries only when the same call could plausibly succeed again.
        self.retryable = retryable


class PermissionDenied(SkylarError):
    """The permission gate said no: a tool may never run without approval."""

    def __init__(self, message: str, *, tool: str = "") -> None:
        super().__init__(message)
        self.tool = tool


class ToolError(SkylarError):
    """A tool ran but failed, or was called with input it cannot use."""

    def __init__(self, message: str, *, tool: str = "") -> None:
        super().__init__(message)
        self.tool = tool


class ValidationError(SkylarError):
    """Input from a model or a user does not fit the expected shape.

    Deliberately not Pydantic's class: models and tools catch this one without
    depending on how validation happens to be implemented today.
    """


@dataclass(frozen=True, slots=True)
class Result[T]:
    """Either a value or the error that stopped it — never both, never neither.

    Callers that expect success use `unwrap()`; callers that can recover use
    `error` or `unwrap_or()`. This keeps exceptions for things that are truly
    exceptional, and makes expected failures (a denied tool) part of the types.
    """

    value: T | None = field(default=None)
    error: SkylarError | None = field(default=None)

    def __post_init__(self) -> None:
        if (self.value is None) == (self.error is None):
            raise ValueError("Result needs exactly one of value or error")

    @property
    def is_ok(self) -> bool:
        return self.error is None

    @classmethod
    def success(cls, value: T) -> Result[T]:
        return cls(value=value)

    @classmethod
    def failure(cls, error: SkylarError) -> Result[T]:
        return cls(error=error)

    def unwrap(self) -> T:
        """The value, or the stored error raised as-is."""
        if self.error is not None:
            raise self.error
        assert self.value is not None  # guaranteed by __post_init__
        return self.value

    def unwrap_or(self, fallback: T) -> T:
        return fallback if self.error is not None or self.value is None else self.value
