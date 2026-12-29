"""Idempotency store for module capability calls.

In-memory by default; pass ``path`` to persist entries across restarts.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class IdempotencyEntry:
    key: str
    body_hash: str
    response: Any


class IdempotencyStore:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._entries: dict[str, IdempotencyEntry] = {}
        if path is not None and path.exists():
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                for item in raw:
                    self._entries[item["key"]] = IdempotencyEntry(
                        key=item["key"],
                        body_hash=item["body_hash"],
                        response=item["response"],
                    )
            except (OSError, ValueError, KeyError, TypeError):
                self._entries = {}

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
        self._flush()

    def conflict(self, key: str, body: Any) -> bool:
        entry = self._entries.get(key)
        if entry is None:
            return False
        return entry.body_hash != self.body_hash(body)

    def _flush(self) -> None:
        if self._path is None:
            return
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            payload = [asdict(e) for e in self._entries.values()]
            self._path.write_text(json.dumps(payload), encoding="utf-8")
        except OSError:
            pass
