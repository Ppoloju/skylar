"""Phase 3.3: the error hierarchy and the shared result type."""

import pytest

from core.errors import (
    ConfigError,
    PermissionDenied,
    ProviderError,
    Result,
    SkylarError,
    ToolError,
    ValidationError,
)


def test_errors_share_one_base() -> None:
    for error in (
        ConfigError("bad setting"),
        ProviderError("down"),
        PermissionDenied("no"),
        ToolError("broke"),
        ValidationError("wrong shape"),
    ):
        assert isinstance(error, SkylarError)


def test_provider_error_carries_retry_information() -> None:
    timeout = ProviderError("timed out", provider="ollama", retryable=True)
    refused = ProviderError("bad request", provider="ollama")

    assert timeout.retryable is True
    assert timeout.provider == "ollama"
    assert refused.retryable is False


def test_tool_errors_name_their_tool() -> None:
    assert PermissionDenied("no", tool="shell").tool == "shell"
    assert ToolError("failed", tool="read_file").tool == "read_file"


def test_result_success_and_failure() -> None:
    success: Result[int] = Result.success(7)
    failure: Result[int] = Result.failure(ProviderError("down"))

    assert success.is_ok
    assert success.unwrap() == 7
    assert not failure.is_ok
    assert failure.unwrap_or(0) == 0


def test_result_unwrap_raises_the_stored_error() -> None:
    error = ValidationError("bad input")

    with pytest.raises(ValidationError) as caught:
        Result[int].failure(error).unwrap()

    assert caught.value is error


def test_result_needs_exactly_one_side() -> None:
    with pytest.raises(ValueError):
        Result[int]()
    with pytest.raises(ValueError):
        Result[int](value=1, error=ValidationError("both"))


def test_every_error_is_an_exception() -> None:
    for error in (
        SkylarError("base"),
        ConfigError("bad setting"),
        ProviderError("down"),
        PermissionDenied("no"),
        ToolError("broke"),
        ValidationError("wrong shape"),
    ):
        assert isinstance(error, Exception)
