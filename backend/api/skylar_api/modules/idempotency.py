"""In-memory idempotency store for module capability calls.

Stores the result of a call keyed by an idempotency key so a repeated call
with the same key and body returns the original result.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


@dataclass
class IdempotencyEntry:
    key: str
    body_hash: str
    response: Any


class IdempotencyStore:
    def __init__(self) -> None:
        self._entries: dict[str, IdempotencyEntry] = {}

    def body_hash(self, body: Any) -> str:
        try:
            text = json.dumps(body, sort_keys=True, default=str)
        except (TypeError, ValueError):
            text = repr(body)
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def get(self, key: str) -> IdempotencyEntry | None:
        return self._entries.get(key)

    def put(self, key: str, body: Any, response: Any) -> None:
        self._entries[key] = IdempotencyEntry(
            key=key, body_hash=self.body_hash(body), response=response
        )

    def conflict(self, key: str, body: Any) -> bool:
        entry = self._entries.get(key)
        if entry is None:
            return False
        return entry.body_hash != self.body_hash(body)
