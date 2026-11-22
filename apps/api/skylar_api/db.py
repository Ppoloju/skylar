"""One async SQLAlchemy engine and the queries the chat API needs.

The URL decides the database: `postgresql+asyncpg://...` in Docker, and a SQLite
file for local development and tests. Nothing here opens a connection at import
time, so building the app in a test costs nothing until a request arrives.

Every write is its own short transaction. That is plenty for one person's
assistant, and it keeps a slow model call from holding a database lock open.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from core.types import Message
from skylar_api.models import AuditEventRow, Base, ConversationRow, MessageRow, SettingRow

__all__ = ["Database"]


def _as_message(row: MessageRow) -> Message:
    return Message(
        id=row.id,
        conversation_id=row.conversation_id,
        role=row.role,  # type: ignore[arg-type]
        content=row.content,
        model=row.model,
        created_at=row.created_at,
    )


def _as_dict(row: MessageRow) -> dict[str, Any]:
    return {
        "id": row.id,
        "conversation_id": row.conversation_id,
        "role": row.role,
        "content": row.content,
        "model": row.model,
        "stopped": row.stopped,
        "created_at": row.created_at.isoformat() if row.created_at else "",
    }


class Database:
    """The only object that talks SQL. Tests can point it at a temporary file."""

    def __init__(self, url: str) -> None:
        self.url = url
        self.engine = create_async_engine(url, pool_pre_ping=True)
        self.sessions: async_sessionmaker[AsyncSession] = async_sessionmaker(
            self.engine, expire_on_commit=False
        )

    async def dispose(self) -> None:
        await self.engine.dispose()

    async def create_schema(self) -> None:
        """Create every table directly.

        Alembic owns real databases; this exists so a test can start with an
        empty temporary file without running migrations first.
        """
        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    # --- conversations and messages -----------------------------------------

    async def get_or_create_conversation(
        self, conversation_id: str, title: str = ""
    ) -> ConversationRow:
        async with self.sessions() as session:
            row = await session.get(ConversationRow, conversation_id)
            if row is None:
                row = ConversationRow(id=conversation_id, title=(title or conversation_id)[:200])
                session.add(row)
                await session.commit()
            return row

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        model: str = "",
        *,
        stopped: bool = False,
    ) -> int:
        """Save one message and return its id."""
        await self.get_or_create_conversation(conversation_id)
        async with self.sessions() as session:
            row = MessageRow(
                conversation_id=conversation_id,
                role=role,
                content=content,
                model=model[:128],
                stopped=stopped,
            )
            session.add(row)
            await session.commit()
            return int(row.id or 0)

    async def _messages(
        self, conversation_id: str, *, after_id: int = 0, limit: int = 50
    ) -> list[Message]:
        statement = (
            select(MessageRow)
            .where(MessageRow.conversation_id == conversation_id)
            .where(MessageRow.id > after_id)
            .order_by(MessageRow.id.desc())
            .limit(limit)
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [_as_message(row) for row in reversed(rows)]

    async def recent_messages(self, conversation_id: str, limit: int = 50) -> list[Message]:
        """The newest messages, oldest first, ready to send to a provider."""
        return await self._messages(conversation_id, limit=limit)

    async def messages_after(
        self, conversation_id: str, after_id: int, limit: int = 80
    ) -> list[Message]:
        """Messages newer than the last one folded into the summary."""
        return await self._messages(conversation_id, after_id=after_id, limit=limit)

    async def recent_message_dicts(
        self, conversation_id: str, limit: int = 100
    ) -> list[dict[str, Any]]:
        """The shape the page reads: plain JSON, oldest first, `stopped` included."""
        statement = (
            select(MessageRow)
            .where(MessageRow.conversation_id == conversation_id)
            .order_by(MessageRow.id.desc())
            .limit(limit)
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [_as_dict(row) for row in reversed(rows)]

    async def set_summary(
        self, conversation_id: str, summary: str, through_id: int, *, title: str = ""
    ) -> None:
        async with self.sessions() as session:
            row = await session.get(ConversationRow, conversation_id)
            if row is None:
                return
            row.summary = summary
            row.summary_through_id = through_id
            if title:
                row.title = title[:200]
            await session.commit()

    async def list_conversations(self, limit: int = 50) -> list[dict[str, Any]]:
        statement = select(ConversationRow).order_by(ConversationRow.updated_at.desc()).limit(limit)
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [
            {
                "id": row.id,
                "title": row.title,
                "created_at": _iso(row.created_at),
                "updated_at": _iso(row.updated_at),
            }
            for row in rows
        ]

    # --- settings and spend --------------------------------------------------

    async def get_setting(self, key: str) -> str | None:
        async with self.sessions() as session:
            row = await session.get(SettingRow, key)
            return None if row is None else row.value

    async def set_setting(self, key: str, value: str) -> None:
        async with self.sessions() as session:
            row = await session.get(SettingRow, key)
            if row is None:
                session.add(SettingRow(key=key, value=value))
            else:
                row.value = value
            await session.commit()

    async def month_spend(self, month: str) -> float:
        """Dollars spent on cloud models this month; survives a restart once saved."""
        raw = await self.get_setting(f"spend:{month}")
        return _as_float(raw)

    async def add_spend(self, usd: float, month: str) -> float:
        """Add to this month's total and return the new one."""
        key = f"spend:{month}"
        async with self.sessions() as session:
            row = await session.get(SettingRow, key)
            total = _as_float(row.value if row is not None else None) + max(usd, 0.0)
            if row is None:
                session.add(SettingRow(key=key, value=json.dumps(round(total, 6))))
            else:
                row.value = json.dumps(round(total, 6))
            await session.commit()
        return round(total, 6)

    # --- audit log -----------------------------------------------------------

    async def add_audit_event(
        self,
        *,
        tool: str,
        state: str,
        run_id: str = "",
        inputs_summary: str = "",
        decided_by: str = "",
    ) -> str:
        event_id = uuid4().hex
        async with self.sessions() as session:
            session.add(
                AuditEventRow(
                    id=event_id,
                    run_id=run_id,
                    tool=tool[:128],
                    state=state,
                    inputs_summary=inputs_summary,
                    decided_by=decided_by[:64],
                )
            )
            await session.commit()
        return event_id

    async def audit_events(self, limit: int = 100) -> list[dict[str, Any]]:
        statement = select(AuditEventRow).order_by(AuditEventRow.created_at.desc()).limit(limit)
        async with self.sessions() as session:
            rows: Sequence[AuditEventRow] = (await session.scalars(statement)).all()
        return [
            {
                "id": row.id,
                "run_id": row.run_id,
                "tool": row.tool,
                "inputs_summary": row.inputs_summary,
                "state": row.state,
                "decided_by": row.decided_by,
                "created_at": _iso(row.created_at),
            }
            for row in rows
        ]


def _as_float(raw: str | None) -> float:
    try:
        return float(json.loads(raw)) if raw else 0.0
    except (TypeError, ValueError, json.JSONDecodeError):
        return 0.0


def _iso(value: datetime) -> str:
    return value.isoformat() if value else ""
