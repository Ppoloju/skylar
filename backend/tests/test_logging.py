"""Phase 3.2: every log line is JSON, carries a request id, and hides secrets."""

from __future__ import annotations

import io
import json
import logging
from collections.abc import Iterator

import pytest

from core.logging import (
    JsonFormatter,
    configure_logging,
    current_request_id,
    redact,
    register_secrets,
    reset_request_id,
    set_request_id,
)


@pytest.fixture
def captured() -> Iterator[tuple[logging.Logger, io.StringIO]]:
    """A private logger writing JSON into memory, so pytest output stays clean."""
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger("skylar.test")
    logger.handlers = [handler]
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    yield logger, stream
    logger.handlers = []


def _lines(stream: io.StringIO) -> list[dict[str, object]]:
    return [json.loads(line) for line in stream.getvalue().splitlines() if line]


def test_lines_are_json_with_the_expected_fields(
    captured: tuple[logging.Logger, io.StringIO],
) -> None:
    logger, stream = captured
    logger.info("something happened", extra={"path": "/api/chat"})

    line = _lines(stream)[0]
    assert line["level"] == "INFO"
    assert line["logger"] == "skylar.test"
    assert line["message"] == "something happened"
    assert line["path"] == "/api/chat"
    assert "time" in line


def test_request_id_is_attached_and_reset(captured: tuple[logging.Logger, io.StringIO]) -> None:
    logger, stream = captured
    token = set_request_id("abc123")
    try:
        logger.info("inside")
    finally:
        reset_request_id(token)
    logger.info("outside")

    inside, outside = _lines(stream)
    assert inside["request_id"] == "abc123"
    assert outside["request_id"] == "-"
    assert current_request_id() == "-"


def test_sensitive_keys_are_masked_at_any_depth(
    captured: tuple[logging.Logger, io.StringIO],
) -> None:
    logger, stream = captured
    logger.info(
        "login",
        extra={
            "access_token": "plain-value",
            "nested": {"api_key": "xyz", "safe": "visible"},
        },
    )

    line = _lines(stream)[0]
    assert line["access_token"] == "***"
    assert line["nested"] == {"api_key": "***", "safe": "visible"}


def test_registered_secrets_never_appear(captured: tuple[logging.Logger, io.StringIO]) -> None:
    # The gate for Phase 3: a token in free text, or in an unusual key name,
    # is replaced before it reaches the log.
    logger, stream = captured
    register_secrets(["super-secret-token"])

    logger.info("calling with super-secret-token now", extra={"detail": "super-secret-token"})
    logger.error("failed", exc_info=ValueError("because super-secret-token"))

    output = stream.getvalue()
    assert "super-secret-token" not in output
    lines = _lines(stream)
    assert lines[0]["message"] == "calling with *** now"
    assert lines[0]["detail"] == "***"
    assert "exception" in lines[1]


def test_a_token_and_a_private_sentence_are_masked_by_value(
    captured: tuple[logging.Logger, io.StringIO],
) -> None:
    # Both are registered values, so both are hidden even inside free text and
    # under a key name that says nothing about being sensitive.
    logger, stream = captured
    token = "skylar-token-0123456789abcdef"
    private = "my sister lives at 12 Rose Lane"
    register_secrets([token, private])

    logger.info(
        "call failed for %s while reading %s",
        token,
        private,
        extra={"detail": f"token={token}; {private}"},
    )

    output = stream.getvalue()
    assert token not in output
    assert private not in output
    line = _lines(stream)[0]
    assert line["message"] == "call failed for *** while reading ***"
    assert line["detail"] == "token=***; ***"


def test_redact_leaves_ordinary_values_alone() -> None:
    assert redact("hello") == "hello"
    assert redact(42) == 42
    assert redact({"count": 2, "items": ["a"]}) == {"count": 2, "items": ["a"]}


def test_configure_logging_installs_one_json_handler() -> None:
    root = logging.getLogger()
    before = list(root.handlers), root.level
    try:
        first = configure_logging("DEBUG")
        second = configure_logging("DEBUG")

        json_handlers = [h for h in root.handlers if isinstance(h.formatter, JsonFormatter)]
        assert len(json_handlers) == 1
        assert root.level == logging.DEBUG
        assert first.formatter is not second.formatter
    finally:
        root.handlers, root.level = before
