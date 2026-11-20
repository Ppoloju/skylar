"""One table, one job: keep the conversation so a restart does not lose it.

Phase 4 moves this to PostgreSQL with SQLAlchemy and Alembic. Until then a single
SQLite file is enough to prove that a message really survives a restart.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT    NOT NULL,
    role            TEXT    NOT NULL CHECK (role IN ('user', 'assistant')),
    content         TEXT    NOT NULL,
    model           TEXT    NOT NULL DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS messages_conversation ON messages (conversation_id, id);
"""


class MessageStore:
    """Small wrapper around SQLite: one short-lived connection per call."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def add(self, conversation_id: str, role: str, content: str, model: str = "") -> int:
        """Save one message and return its id."""
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO messages (conversation_id, role, content, model) VALUES (?, ?, ?, ?)",
                (conversation_id, role, content, model),
            )
            return int(cursor.lastrowid or 0)

    def recent(self, limit: int = 50, conversation_id: str | None = None) -> list[dict[str, Any]]:
        """The newest messages, oldest first, so the page can render them in order.

        With `conversation_id` the limit applies inside that one conversation; without
        it, to all of them. Filtering in SQL matters: taking the newest N rows first and
        filtering afterwards silently drops history once there are two conversations.
        """
        query = (
            "SELECT id, conversation_id, role, content, model, created_at FROM messages"
            + (" WHERE conversation_id = ?" if conversation_id is not None else "")
            + " ORDER BY id DESC LIMIT ?"
        )
        params: tuple[Any, ...] = (
            (conversation_id, limit) if conversation_id is not None else (limit,)
        )
        with self._connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [dict(row) for row in reversed(rows)]
