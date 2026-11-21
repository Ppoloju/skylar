"""One JSON line per event, a request id on every line, and no secrets in either.

`configure_logging()` installs the handler; `set_request_id()` gives the current
task an id that every record in it inherits. Values are redacted twice: by key
name (`access_token=...`) and by exact secret value, so a token that leaks into a
free-text message is still replaced before it reaches the log.
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Iterable, Mapping
from contextvars import ContextVar, Token
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

__all__ = [
    "JsonFormatter",
    "configure_logging",
    "current_request_id",
    "redact",
    "register_secrets",
    "reset_request_id",
    "set_request_id",
]

REDACTED = "***"

# A key containing any of these words has its value masked, whatever it is.
SENSITIVE_KEY_PARTS = (
    "token",
    "secret",
    "password",
    "api_key",
    "apikey",
    "authorization",
    "cookie",
)

# LogRecord always has these; anything else was passed through `extra`.
_RESERVED_FIELDS = frozenset(
    {
        "name",
        "msg",
        "args",
        "levelname",
        "levelno",
        "pathname",
        "filename",
        "module",
        "exc_info",
        "exc_text",
        "stack_info",
        "lineno",
        "funcName",
        "created",
        "msecs",
        "relativeCreated",
        "thread",
        "threadName",
        "processName",
        "process",
        "taskName",
        "message",
        "asctime",
    }
)

_request_id: ContextVar[str] = ContextVar("request_id", default="-")
_secrets: set[str] = set()


def register_secrets(values: Iterable[str]) -> None:
    """Remember literal secrets so they can be masked even inside free text.

    Very short values are ignored: masking every "a" would hide the message
    instead of the secret.
    """
    for value in values:
        cleaned = value.strip()
        if len(cleaned) >= 4:
            _secrets.add(cleaned)


def current_request_id() -> str:
    return _request_id.get()


def set_request_id(value: str | None = None) -> Token[str]:
    """Start a request id for this task. Pass the token to `reset_request_id`."""
    return _request_id.set(value or uuid4().hex[:12])


def reset_request_id(token: Token[str]) -> None:
    _request_id.reset(token)


def _is_sensitive(key: str) -> bool:
    lowered = key.lower()
    return any(part in lowered for part in SENSITIVE_KEY_PARTS)


def _mask_secrets(text: str) -> str:
    for secret in _secrets:
        if secret in text:
            text = text.replace(secret, REDACTED)
    return text


def redact(value: object) -> object:
    """Mask sensitive keys and registered secret values, at any depth."""
    if isinstance(value, str):
        return _mask_secrets(value)
    if isinstance(value, Mapping):
        return {
            str(key): REDACTED if _is_sensitive(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    return value


class JsonFormatter(logging.Formatter):
    """Format a record as one JSON object, ready for a file or `journalctl`."""

    def format(self, record: logging.LogRecord) -> str:
        created = datetime.fromtimestamp(record.created, tz=UTC)
        payload: dict[str, Any] = {
            "time": created.isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "request_id": current_request_id(),
            "message": redact(record.getMessage()),
        }
        for key, value in record.__dict__.items():
            if key in _RESERVED_FIELDS or key.startswith("_"):
                continue
            payload[key] = REDACTED if _is_sensitive(key) else redact(value)
        if record.exc_info:
            payload["exception"] = redact(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: int | str = logging.INFO) -> logging.Handler:
    """Send JSON logs to stdout and return the handler (tests swap its stream).

    Calling it twice replaces SKYLAR's own handler instead of stacking duplicates.
    """
    root = logging.getLogger()
    # Recognise our own handler by its formatter, so calling this twice replaces
    # it instead of printing every line twice.
    for handler in list(root.handlers):
        if isinstance(handler.formatter, JsonFormatter):
            root.removeHandler(handler)
    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(JsonFormatter())
    root.addHandler(handler)
    root.setLevel(level)
    return handler
