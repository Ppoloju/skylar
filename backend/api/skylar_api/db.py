"""One async SQLAlchemy engine and the queries the chat API needs.

The URL decides the database: `postgresql+asyncpg://...` when one is configured,
and a SQLite file for local development and tests. Nothing here opens a connection at import
time, so building the app in a test costs nothing until a request arrives.

Every write is its own short transaction. That is plenty for one person's
assistant, and it keeps a slow model call from holding a database lock open.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from typing import Any, cast
from uuid import uuid4

from sqlalchemy import delete, func, select, update
from sqlalchemy.engine import CursorResult
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from core.types import Message
from memory import ACTIVE, Chunk, Document, MemoryEntry
from skylar_agents.budgets import DailyUsage
from skylar_agents.runs import ACTIVE_STATUSES, RUNNING, Run, check_final_status
from skylar_agents.tasks import Task
from skylar_api.models import (
    AuditEventRow,
    Base,
    ChunkRow,
    ConversationRow,
    DeviceTokenRow,
    DocumentRow,
    MemoryRow,
    MessageRow,
    ModuleTokenRow,
    RunRow,
    SettingRow,
    TaskRow,
)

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
        "memories_used": _json_list(row.memories_used),
        "citations": _json_list(row.citations),
        "created_at": row.created_at.isoformat() if row.created_at else "",
    }


def _as_memory(row: MemoryRow) -> MemoryEntry:
    return MemoryEntry(
        id=row.id,
        scope=row.scope,
        text=row.text,
        source=row.source,
        status=row.status,
        untrusted=row.untrusted,
        supersedes_id=row.supersedes_id,
        created_at=row.created_at,
        expires_at=row.expires_at,
    )


def _as_document(row: DocumentRow) -> Document:
    return Document(
        id=row.id,
        name=row.name,
        kind=row.kind,
        size=row.size,
        pages=row.pages,
        chunks=row.chunks,
        created_at=row.created_at,
    )


def _as_chunk(row: ChunkRow, document: str) -> Chunk:
    return Chunk(
        document_id=row.document_id,
        document=document,
        page=row.page,
        index=row.chunk_index,
        text=row.text,
    )


def _vector(raw: str) -> list[float]:
    """An embedding back from its JSON column; an unreadable one is simply empty."""
    try:
        data = json.loads(raw) if raw else []
    except ValueError:
        return []
    if not isinstance(data, list):
        return []
    return [float(value) for value in data]


def _json_list(raw: str) -> list[Any]:
    try:
        data = json.loads(raw) if raw else []
    except ValueError:
        return []
    return data if isinstance(data, list) else []


def _json_object(raw: str) -> dict[str, Any]:
    """A JSON object back from its column; an unreadable one is simply empty."""
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _as_run(row: RunRow) -> Run:
    return Run(
        id=row.id,
        agent=row.agent,
        task_id=row.task_id,
        status=row.status,
        steps=row.steps,
        turns=row.turns,
        tokens_in=row.tokens_in,
        tokens_out=row.tokens_out,
        cost_usd=row.cost_usd,
        ttft_ms=row.ttft_ms,
        tools={str(name): int(count) for name, count in _json_object(row.tools).items()},
        memory_read=tuple(str(item) for item in _json_list(row.memory_read)),
        memory_written=tuple(str(item) for item in _json_list(row.memory_written)),
        errors=tuple(str(item) for item in _json_list(row.errors)),
        started_at=row.started_at,
        finished_at=row.finished_at,
    )


def _as_task(row: TaskRow) -> Task:
    return Task(
        id=row.id,
        title=row.title,
        description=row.description,
        assigned_agent=row.assigned_agent,
        created_by=row.created_by,
        parent_task=row.parent_task,
        status=row.status,
        result_summary=row.result_summary,
        memory_refs=tuple(str(item) for item in _json_list(row.memory_refs)),
        checked_out_by_run=row.checked_out_by_run or "",
        locked_at=row.locked_at,
        status_version=row.status_version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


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
        memories_used: list[dict[str, Any]] | None = None,
        citations: list[dict[str, Any]] | None = None,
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
                memories_used=json.dumps(memories_used or []),
                citations=json.dumps(citations or []),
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

    # --- scoped memory (Phase 7) ---------------------------------------------
    #
    # These methods are the `MemoryRepository` the memory package talks to: the
    # package decides what may be written and read, this object owns the SQL.

    async def insert_memory(
        self,
        *,
        scope: str,
        text: str,
        source: str,
        status: str,
        untrusted: bool,
        supersedes_id: str | None,
        embedding: Sequence[float],
    ) -> MemoryEntry:
        row = MemoryRow(
            id=uuid4().hex,
            scope=scope,
            text=text,
            source=source,
            status=status,
            untrusted=untrusted,
            supersedes_id=supersedes_id,
            embedding=json.dumps([round(float(value), 6) for value in embedding]),
        )
        async with self.sessions() as session:
            session.add(row)
            await session.commit()
            await session.refresh(row)
            return _as_memory(row)

    async def list_memories(
        self,
        *,
        scope: str | None = None,
        status: str | None = None,
        contains: str | None = None,
        limit: int = 200,
    ) -> list[MemoryEntry]:
        """Newest first, optionally narrowed by scope, status or a substring."""
        statement = select(MemoryRow)
        if scope:
            statement = statement.where(MemoryRow.scope == scope)
        if status:
            statement = statement.where(MemoryRow.status == status)
        if contains and contains.strip():
            statement = statement.where(MemoryRow.text.ilike(f"%{contains.strip()}%"))
        statement = statement.order_by(MemoryRow.created_at.desc(), MemoryRow.id.desc()).limit(
            max(1, min(limit, 10_000))
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [_as_memory(row) for row in rows]

    async def get_memory(self, memory_id: str) -> MemoryEntry | None:
        async with self.sessions() as session:
            row = await session.get(MemoryRow, memory_id)
            return None if row is None else _as_memory(row)

    async def update_memory(
        self,
        memory_id: str,
        *,
        text: str | None = None,
        status: str | None = None,
        embedding: Sequence[float] | None = None,
    ) -> MemoryEntry | None:
        async with self.sessions() as session:
            row = await session.get(MemoryRow, memory_id)
            if row is None:
                return None
            if text is not None:
                row.text = text
            if status is not None:
                row.status = status
            if embedding is not None:
                row.embedding = json.dumps([round(float(value), 6) for value in embedding])
            await session.commit()
            await session.refresh(row)
            return _as_memory(row)

    async def delete_memory(self, memory_id: str) -> bool:
        """Delete the row, embedding and all; retrieval cannot find it afterwards."""
        async with self.sessions() as session:
            row = await session.get(MemoryRow, memory_id)
            if row is None:
                return False
            await session.delete(row)
            await session.commit()
            return True

    async def memory_vectors(
        self, *, scopes: Sequence[str], status: str = ACTIVE
    ) -> list[tuple[MemoryEntry, list[float]]]:
        """Every readable entry with its vector, for ranking in the service."""
        if not scopes:
            return []
        statement = select(MemoryRow).where(
            MemoryRow.scope.in_(list(scopes)), MemoryRow.status == status
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [(_as_memory(row), _vector(row.embedding)) for row in rows]

    # --- documents and chunks (Phase 7.6) ------------------------------------

    async def insert_document(
        self,
        *,
        name: str,
        kind: str,
        sha256: str,
        size: int,
        pages: int,
        chunks: Sequence[tuple[int | None, str, Sequence[float]]],
    ) -> Document:
        """Store the upload and its chunks in one transaction.

        One transaction matters: a document with no chunks would look imported
        but answer nothing, and half a document is worse than none of it.
        """
        document_id = uuid4().hex
        row = DocumentRow(
            id=document_id,
            name=name,
            kind=kind,
            sha256=sha256,
            size=size,
            pages=pages,
            chunks=len(chunks),
        )
        async with self.sessions() as session:
            session.add(row)
            # Flush the document first: PostgreSQL checks the chunk's foreign key
            # at insert time, and SQLAlchemy sees no relationship to order by.
            await session.flush()
            for index, (page, text, embedding) in enumerate(chunks):
                session.add(
                    ChunkRow(
                        id=uuid4().hex,
                        document_id=document_id,
                        chunk_index=index,
                        page=page,
                        text=text,
                        embedding=json.dumps([round(float(value), 6) for value in embedding]),
                    )
                )
            await session.commit()
            await session.refresh(row)
            return _as_document(row)

    async def list_documents(self) -> list[Document]:
        """Newest first, without loading any chunk text."""
        statement = select(DocumentRow).order_by(
            DocumentRow.created_at.desc(), DocumentRow.id.desc()
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [_as_document(row) for row in rows]

    async def delete_document(self, document_id: str) -> bool:
        """Delete the document and every chunk, so nothing of it can be cited."""
        async with self.sessions() as session:
            row = await session.get(DocumentRow, document_id)
            if row is None:
                return False
            chunks = (
                await session.scalars(select(ChunkRow).where(ChunkRow.document_id == document_id))
            ).all()
            for chunk in chunks:
                await session.delete(chunk)
            await session.delete(row)
            await session.commit()
            return True

    async def chunk_vectors(self) -> list[tuple[Chunk, list[float]]]:
        """Every chunk with its vector and its document's name, for ranking."""
        statement = select(ChunkRow, DocumentRow.name).join(
            DocumentRow, ChunkRow.document_id == DocumentRow.id
        )
        async with self.sessions() as session:
            rows = (await session.execute(statement)).all()
        return [(_as_chunk(chunk, name), _vector(chunk.embedding)) for chunk, name in rows]

    # --- task board (Phase 10.4) ---------------------------------------------

    async def create_task(
        self,
        *,
        title: str,
        assigned_agent: str,
        created_by: str,
        description: str = "",
        parent_task: str | None = None,
    ) -> Task:
        """Put one task on the board, open and unclaimed."""
        row = TaskRow(
            id=uuid4().hex,
            title=title,
            description=description,
            assigned_agent=assigned_agent,
            created_by=created_by,
            parent_task=parent_task,
        )
        async with self.sessions() as session:
            session.add(row)
            await session.commit()
            await session.refresh(row)
            return _as_task(row)

    async def list_tasks(
        self,
        *,
        status: str | None = None,
        assigned_agent: str | None = None,
        limit: int = 100,
    ) -> list[Task]:
        """Newest first, optionally narrowed to one status or one agent."""
        statement = select(TaskRow)
        if status:
            statement = statement.where(TaskRow.status == status)
        if assigned_agent:
            statement = statement.where(TaskRow.assigned_agent == assigned_agent)
        statement = statement.order_by(TaskRow.created_at.desc(), TaskRow.id.desc()).limit(
            max(1, min(limit, 1000))
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [_as_task(row) for row in rows]

    async def get_task(self, task_id: str) -> Task | None:
        async with self.sessions() as session:
            row = await session.get(TaskRow, task_id)
            return None if row is None else _as_task(row)

    async def checkout_task(self, task_id: str, run_id: str) -> Task | None:
        """Claim an open, unclaimed task for one run; None means another run has it.

        The claim is one conditional `UPDATE`, not a read and then a write: the
        database decides which of two racing runs wins, by the row count of a
        statement that can only match while the lock is still NULL. A task that is
        missing, already held or already finished matches nothing.
        """
        statement = (
            update(TaskRow)
            .where(
                TaskRow.id == task_id,
                TaskRow.status == "open",
                TaskRow.checked_out_by_run.is_(None),
            )
            .values(
                checked_out_by_run=run_id,
                locked_at=datetime.now(UTC),
                status="checked_out",
                status_version=TaskRow.status_version + 1,
            )
        )
        async with self.sessions() as session:
            claimed = cast(CursorResult[Any], await session.execute(statement)).rowcount
            await session.commit()
        if not claimed:
            return None
        return await self.get_task(task_id)

    async def finish_task(
        self,
        task_id: str,
        *,
        run_id: str,
        status: str,
        result_summary: str = "",
        expected_version: int,
    ) -> Task | None:
        """Record one run's result, and only if that run still holds the task.

        `expected_version` is the version the run read when it claimed the task, so
        a run whose task was already finished (or handed on) cannot overwrite the
        newer outcome with its own.
        """
        statement = (
            update(TaskRow)
            .where(
                TaskRow.id == task_id,
                TaskRow.checked_out_by_run == run_id,
                TaskRow.status_version == expected_version,
            )
            .values(
                status=status,
                result_summary=result_summary,
                checked_out_by_run=None,
                locked_at=None,
                status_version=TaskRow.status_version + 1,
            )
        )
        async with self.sessions() as session:
            finished = cast(CursorResult[Any], await session.execute(statement)).rowcount
            await session.commit()
        if not finished:
            return None
        return await self.get_task(task_id)

    # --- runs (Phase 10.6) ---------------------------------------------------

    async def create_run(self, *, agent: str, task_id: str | None = None, run_id: str = "") -> Run:
        """Open a run record. It starts `running`; only a finish may end it.

        `run_id` lets a caller that already reserved a concurrency slot (10.9's
        coordinator) open the row under the id it holds.
        """
        row = RunRow(id=run_id or uuid4().hex, agent=agent, task_id=task_id, status=RUNNING)
        async with self.sessions() as session:
            session.add(row)
            await session.commit()
            await session.refresh(row)
            return _as_run(row)

    async def get_run(self, run_id: str) -> Run | None:
        async with self.sessions() as session:
            row = await session.get(RunRow, run_id)
            return None if row is None else _as_run(row)

    async def list_runs(
        self,
        *,
        agent: str | None = None,
        status: str | None = None,
        task_id: str | None = None,
        limit: int = 100,
    ) -> list[Run]:
        """Newest first, optionally narrowed to one agent, status or task."""
        statement = select(RunRow)
        if agent:
            statement = statement.where(RunRow.agent == agent)
        if status:
            statement = statement.where(RunRow.status == status)
        if task_id:
            statement = statement.where(RunRow.task_id == task_id)
        statement = statement.order_by(RunRow.started_at.desc(), RunRow.id.desc()).limit(
            max(1, min(limit, 1000))
        )
        async with self.sessions() as session:
            rows = (await session.scalars(statement)).all()
        return [_as_run(row) for row in rows]

    async def finish_run(
        self,
        run_id: str,
        *,
        status: str,
        steps: int = 0,
        turns: int = 0,
        tokens_in: int = 0,
        tokens_out: int = 0,
        cost_usd: float = 0.0,
        ttft_ms: int = 0,
        tools: Mapping[str, int] | None = None,
        memory_read: Sequence[str] = (),
        memory_written: Sequence[str] = (),
        errors: Sequence[str] = (),
    ) -> Run | None:
        """Write one run's outcome, once, and only while the run is still active.

        The conditional `UPDATE` is what makes the record honest: a run that was
        already finished (or never existed) matches no row, so a late or second
        result returns None instead of overwriting the first one.
        """
        check_final_status(status)
        statement = (
            update(RunRow)
            .where(RunRow.id == run_id, RunRow.status.in_(ACTIVE_STATUSES))
            .values(
                status=status,
                steps=max(steps, 0),
                turns=max(turns, 0),
                tokens_in=max(tokens_in, 0),
                tokens_out=max(tokens_out, 0),
                cost_usd=max(cost_usd, 0.0),
                ttft_ms=max(ttft_ms, 0),
                tools=json.dumps(dict(tools or {})),
                memory_read=json.dumps(list(memory_read)),
                memory_written=json.dumps(list(memory_written)),
                errors=json.dumps(list(errors)),
                finished_at=datetime.now(UTC),
            )
        )
        async with self.sessions() as session:
            finished = cast(CursorResult[Any], await session.execute(statement)).rowcount
            await session.commit()
        if not finished:
            return None
        return await self.get_run(run_id)

    async def usage_on(self, day: str) -> DailyUsage:
        """Runs started on one UTC day, and the tokens they have spent so far.

        Counted from the record rather than a counter in memory, so a restart does
        not hand the day a fresh budget. `date()` works on SQLite and PostgreSQL;
        a few dozen rows a day do not need an index of their own.
        """
        statement = select(
            func.count(RunRow.id),
            func.coalesce(func.sum(RunRow.tokens_in + RunRow.tokens_out), 0),
        ).where(func.date(RunRow.started_at) == date.fromisoformat(day))
        async with self.sessions() as session:
            row = (await session.execute(statement)).one()
        return DailyUsage(day=day, runs=int(row[0] or 0), tokens=int(row[1] or 0))

    # --- device tokens (Phase 12.4) ------------------------------------------

    async def create_device(self, *, name: str, token_hash: str) -> DeviceTokenRow:
        """Store one paired device; the token itself is never stored."""
        row = DeviceTokenRow(id=uuid4().hex, name=name[:80], token_hash=token_hash)
        async with self.sessions() as session:
            session.add(row)
            await session.commit()
        return row

    async def find_active_device(self, token_hash: str) -> DeviceTokenRow | None:
        """The paired device for this hash, unless it has been revoked."""
        statement = (
            select(DeviceTokenRow)
            .where(DeviceTokenRow.token_hash == token_hash)
            .where(DeviceTokenRow.revoked_at.is_(None))
        )
        async with self.sessions() as session:
            return (await session.scalars(statement)).first()

    async def touch_device(self, device_id: str) -> None:
        """Record that this device made a request just now."""
        async with self.sessions() as session:
            row = await session.get(DeviceTokenRow, device_id)
            if row is not None:
                row.last_used_at = datetime.now(UTC)
                await session.commit()

    async def list_devices(self) -> list[DeviceTokenRow]:
        """Every paired device, newest first, revoked ones included."""
        statement = select(DeviceTokenRow).order_by(DeviceTokenRow.created_at.desc())
        async with self.sessions() as session:
            return list((await session.scalars(statement)).all())

    async def revoke_device(self, device_id: str) -> bool:
        """Mark one device revoked; False only when the id does not exist."""
        async with self.sessions() as session:
            row = await session.get(DeviceTokenRow, device_id)
            if row is None:
                return False
            if row.revoked_at is None:
                row.revoked_at = datetime.now(UTC)
                await session.commit()
            return True

    # --- central module tokens ------------------------------------------------

    async def rotate_module_token(
        self, *, module_id: str, label: str, token_hash: str
    ) -> ModuleTokenRow:
        """Add a new active token hash and mark older active ones retiring."""
        async with self.sessions() as session:
            duplicate = (
                await session.scalars(
                    select(ModuleTokenRow)
                    .where(ModuleTokenRow.module_id == module_id)
                    .where(ModuleTokenRow.label == label)
                )
            ).first()
            if duplicate is not None:
                raise ValueError(f"a token with label {label!r} already exists for {module_id}")
            rows = (
                await session.scalars(
                    select(ModuleTokenRow)
                    .where(ModuleTokenRow.module_id == module_id)
                    .where(ModuleTokenRow.status == "active")
                )
            ).all()
            for old in rows:
                old.status = "retiring"
            row = ModuleTokenRow(
                id=uuid4().hex,
                module_id=module_id,
                label=label,
                token_hash=token_hash,
                status="active",
            )
            session.add(row)
            await session.commit()
            return row

    async def revoke_module_token(self, *, module_id: str, label: str) -> ModuleTokenRow | None:
        """Mark one module token revoked and return its row."""
        async with self.sessions() as session:
            row = (
                await session.scalars(
                    select(ModuleTokenRow)
                    .where(ModuleTokenRow.module_id == module_id)
                    .where(ModuleTokenRow.label == label)
                )
            ).first()
            if row is None:
                return None
            if row.status != "revoked":
                row.status = "revoked"
                row.revoked_at = datetime.now(UTC)
                await session.commit()
            return row

    async def list_module_tokens(self, module_id: str | None = None) -> list[ModuleTokenRow]:
        statement = select(ModuleTokenRow).order_by(ModuleTokenRow.created_at.desc())
        if module_id is not None:
            statement = statement.where(ModuleTokenRow.module_id == module_id)
        async with self.sessions() as session:
            return list((await session.scalars(statement)).all())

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

    # --- export and delete everything (Phase 11.3) ---------------------------

    async def export_all(self) -> dict[str, Any]:
        """Every stored row as JSON, with the vectors a person cannot use left out."""
        tables = (
            ("conversations", ConversationRow),
            ("messages", MessageRow),
            ("memories", MemoryRow),
            ("documents", DocumentRow),
            ("chunks", ChunkRow),
            ("tasks", TaskRow),
            ("runs", RunRow),
            ("audit_events", AuditEventRow),
            ("settings", SettingRow),
        )
        data: dict[str, Any] = {
            "version": 1,
            "exported_at": datetime.now(UTC).isoformat(),
        }
        async with self.sessions() as session:
            for name, model in tables:
                rows = (await session.scalars(select(model))).all()
                data[name] = [_row_dict(row) for row in rows]
        return data

    async def delete_all(self) -> dict[str, int]:
        """Delete every row this app wrote, children first; the schema stays."""
        order = (
            DeviceTokenRow,
            ModuleTokenRow,
            ChunkRow,
            DocumentRow,
            MessageRow,
            ConversationRow,
            RunRow,
            TaskRow,
            MemoryRow,
            AuditEventRow,
            SettingRow,
        )
        counts: dict[str, int] = {}
        async with self.sessions() as session:
            for model in order:
                result = await session.execute(delete(model))
                counts[model.__tablename__] = int(getattr(result, "rowcount", 0) or 0)
            await session.commit()
        return counts


def _row_dict(row: Any) -> dict[str, Any]:
    """One ORM row as JSON: datetimes as ISO text, embeddings left out."""
    data: dict[str, Any] = {}
    for column in row.__table__.columns:
        if column.name == "embedding":
            continue
        value = getattr(row, column.name)
        data[column.name] = value.isoformat() if isinstance(value, datetime) else value
    return data


def _as_float(raw: str | None) -> float:
    try:
        return float(json.loads(raw)) if raw else 0.0
    except (TypeError, ValueError, json.JSONDecodeError):
        return 0.0


def _iso(value: datetime) -> str:
    return value.isoformat() if value else ""
