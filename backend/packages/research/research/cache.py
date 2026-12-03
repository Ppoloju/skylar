"""Phase 8.6: a question asked twice is answered once.

Research is the most expensive turn SKYLAR has: two model calls, a handful of
searches and up to a few page downloads. A reader who asks the same thing again,
or who reloads a page, should not pay for it a second time, so a finished answer
can be kept and handed back for a while.

The store is a small SQLite file with three columns — key, JSON payload, time —
so it needs no extra dependency and survives a restart. The key covers the
normalised question *and* every limit that shaped the answer: raising
`max_sources` must not hand back an answer built from fewer.

Only a finished answer is cached, and nothing here is ever re-prompted: a hit
returns the recorded answer and its sources as they were. Expired entries are
deleted on the way past, and a damaged row is treated as a miss rather than an
error — a cache is allowed to be useless, never to break the turn.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from core.errors import ValidationError

__all__ = ["DEFAULT_TTL_S", "ResearchCache", "SQLiteResearchCache", "cache_key"]

# Six hours: search results move, but not so fast that a second question an hour
# later deserves a second set of downloads.
DEFAULT_TTL_S = 6 * 60 * 60
_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS research_cache ("
    "key TEXT PRIMARY KEY, payload TEXT NOT NULL, stored_at REAL NOT NULL)"
)


class ResearchCache(Protocol):
    """The two calls the pipeline makes. A test can stand in with a dict."""

    def get(self, key: str) -> dict[str, object] | None: ...

    def put(self, key: str, payload: dict[str, object]) -> None: ...


def cache_key(
    question: str,
    *,
    max_queries: int,
    results_per_query: int,
    max_sources: int,
    source_chars: int,
) -> str:
    """One key for one question, with the limits that shaped its answer.

    Case and spacing are folded because "What is a cache?" and "what is a
    cache" are the same question; the limits are included because they decide
    how many sources an answer has and how much of each was read.
    """
    material = json.dumps(
        {
            "question": " ".join(question.split()).casefold(),
            "limits": {
                "max_queries": max_queries,
                "results_per_query": results_per_query,
                "max_sources": max_sources,
                "source_chars": source_chars,
            },
        },
        sort_keys=True,
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


class SQLiteResearchCache:
    """Finished answers in one SQLite table, with a time limit on each."""

    def __init__(
        self,
        path: str | Path,
        *,
        ttl_s: float = DEFAULT_TTL_S,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if ttl_s <= 0:
            raise ValidationError("a cache needs a lifetime longer than zero")
        self._path = Path(path)
        self._ttl_s = ttl_s
        self._clock = clock
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._write(_SCHEMA)

    def get(self, key: str) -> dict[str, object] | None:
        row = self._read("SELECT payload, stored_at FROM research_cache WHERE key = ?", (key,))
        if row is None:
            return None
        payload, stored_at = row
        if self._clock() - stored_at > self._ttl_s:
            self._drop(key)
            return None
        try:
            loaded = json.loads(payload)
        except json.JSONDecodeError:
            # A half-written or hand-edited row is a miss, not a crash.
            self._drop(key)
            return None
        if not isinstance(loaded, dict):
            self._drop(key)
            return None
        return loaded

    def put(self, key: str, payload: dict[str, object]) -> None:
        """Store an answer, and clear out whatever has expired behind it."""
        self._write(
            "DELETE FROM research_cache WHERE stored_at < ?",
            (self._clock() - self._ttl_s,),
        )
        self._write(
            "INSERT OR REPLACE INTO research_cache (key, payload, stored_at) VALUES (?, ?, ?)",
            (key, json.dumps(payload), self._clock()),
        )

    def _drop(self, key: str) -> None:
        self._write("DELETE FROM research_cache WHERE key = ?", (key,))

    def _read(self, sql: str, params: tuple[object, ...]) -> tuple[str, float] | None:
        """One row of `SELECT payload, stored_at`, as the two columns it selects."""
        with sqlite3.connect(self._path) as connection:
            row = connection.execute(sql, params).fetchone()
        if row is None:
            return None
        return str(row[0]), float(row[1])

    def _write(self, sql: str, params: tuple[object, ...] = ()) -> None:
        with sqlite3.connect(self._path) as connection:
            connection.execute(sql, params)
