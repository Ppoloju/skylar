"""The four Phase 4 tables, as SQLAlchemy models.

`conversations` groups messages and remembers the running summary of the part
that has fallen out of the window. `messages` is the history itself, including a
`stopped` flag for a reply the user (or a disconnect) cut short. `settings` is a
small key/value table, used for the month's model spend. `audit_events` is the
append-only tool log from Phase 3, now stored instead of kept in memory.

The same models build the schema in tests and are what Alembic compares against,
so a column added here cannot silently be missing from a migration.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

__all__ = [
    "AuditEventRow",
    "Base",
    "ChunkRow",
    "ConversationRow",
    "DeviceTokenRow",
    "DocumentRow",
    "MemoryRow",
    "MessageRow",
    "ModuleTokenRow",
    "RunRow",
    "SettingRow",
    "TaskRow",
]


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    """Shared metadata: Alembic and the test helper both read it."""


class ConversationRow(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), default="")
    # Older turns are folded into this text instead of being sent to the model.
    summary: Mapped[str] = mapped_column(Text, default="")
    summary_through_id: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )


class MessageRow(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(String(128), default="")
    stopped: Mapped[bool] = mapped_column(Boolean, default=False)
    # A snapshot of the memories this answer was given, as a JSON list of
    # {id, text}. Editing a memory later must not rewrite what a reply rested on.
    memories_used: Mapped[str] = mapped_column(Text, default="[]")
    # The passages a document answer cited, as a JSON list of
    # {document_id, document, page, text}; same snapshot rule as memories.
    citations: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (Index("ix_messages_conversation_id_id", "conversation_id", "id"),)


class MemoryRow(Base):
    """One scoped memory (Phase 7).

    `embedding` is a JSON array of floats rather than a vector column, so SQLite
    and PostgreSQL take the same path (ADR-015). `status` is `proposed` for a
    shared write waiting for review, `active` once it may be retrieved, and
    `archived` when it was rejected or replaced.
    """

    __tablename__ = "memories"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    scope: Mapped[str] = mapped_column(String(64), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(200), default="user")
    status: Mapped[str] = mapped_column(String(16), default="active")
    untrusted: Mapped[bool] = mapped_column(Boolean, default=False)
    supersedes_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    embedding: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_memories_scope", "scope"),
        Index("ix_memories_status", "status"),
    )


class DocumentRow(Base):
    """One uploaded PDF or DOCX (Phase 7.6).

    The file itself is not kept: extraction happens on upload, and only the
    chunks are stored, which is all retrieval needs and enough to delete later.
    """

    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), default="")
    size: Mapped[int] = mapped_column(Integer, default=0)
    pages: Mapped[int] = mapped_column(Integer, default=0)
    chunks: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class ChunkRow(Base):
    """One passage of a document, with its page and its embedding (ADR-015)."""

    __tablename__ = "chunks"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    document_id: Mapped[str] = mapped_column(
        String(32), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[str] = mapped_column(Text, default="[]")

    __table_args__ = (Index("ix_chunks_document_id", "document_id"),)


class TaskRow(Base):
    """One task on the board (Phase 10.4).

    `checked_out_by_run` is the lock: a NULL means the task is free, and a run id
    means that run holds it. Checkout is one conditional `UPDATE` that only touches
    a row whose lock is still NULL, so two runs racing cannot both win. `status_version`
    moves on every claim and result, so a stale run cannot overwrite a newer outcome.
    """

    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    assigned_agent: Mapped[str] = mapped_column(String(32), nullable=False)
    # `user`, `coordinator`, or the id of an agent that may delegate this work.
    created_by: Mapped[str] = mapped_column(String(64), nullable=False)
    parent_task: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(16), default="open")
    result_summary: Mapped[str] = mapped_column(Text, default="")
    # Which memories the run used or created, as a JSON list of ids.
    memory_refs: Mapped[str] = mapped_column(Text, default="[]")
    checked_out_by_run: Mapped[str | None] = mapped_column(String(64), nullable=True)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status_version: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    __table_args__ = (
        Index("ix_tasks_status", "status"),
        Index("ix_tasks_assigned_agent", "assigned_agent"),
    )


class RunRow(Base):
    """One agent run (Phase 10.6), from its start to the way it ended.

    The counts are columns so the runs list is one query: `steps` is the tool steps
    the loop took, `turns` the model calls (ADR-016), `tokens_in`/`tokens_out` and
    `cost_usd` what it spent, and `ttft_ms` how long the first token took. The names
    and lists are JSON, so SQLite and PostgreSQL store them the same way. `status`
    is written to a final value once; the update only matches a row that is still
    active, so a late result cannot rewrite a finished run.
    """

    __tablename__ = "runs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    agent: Mapped[str] = mapped_column(String(32), nullable=False)
    task_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(24), default="running")
    steps: Mapped[int] = mapped_column(Integer, default=0)
    turns: Mapped[int] = mapped_column(Integer, default=0)
    tokens_in: Mapped[int] = mapped_column(Integer, default=0)
    tokens_out: Mapped[int] = mapped_column(Integer, default=0)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    ttft_ms: Mapped[int] = mapped_column(Integer, default=0)
    # Tool name to call count, as a JSON object.
    tools: Mapped[str] = mapped_column(Text, default="{}")
    memory_read: Mapped[str] = mapped_column(Text, default="[]")
    memory_written: Mapped[str] = mapped_column(Text, default="[]")
    errors: Mapped[str] = mapped_column(Text, default="[]")
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_runs_agent", "agent"),
        Index("ix_runs_status", "status"),
        Index("ix_runs_task_id", "task_id"),
    )


class DeviceTokenRow(Base):
    """One paired device token (Phase 12.4).

    Only the SHA-256 hash is stored. Revoking sets `revoked_at`; the row stays so
    the list can show that the device was revoked.
    """

    __tablename__ = "device_tokens"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ModuleTokenRow(Base):
    """One rotated central module token record. Only the SHA-256 hash is stored."""

    __tablename__ = "module_tokens"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    module_id: Mapped[str] = mapped_column(String(64), index=True)
    label: Mapped[str] = mapped_column(String(80), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (UniqueConstraint("module_id", "label", name="uq_module_tokens_module_label"),)


class SettingRow(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )


class AuditEventRow(Base):
    __tablename__ = "audit_events"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), default="")
    tool: Mapped[str] = mapped_column(String(128), nullable=False)
    inputs_summary: Mapped[str] = mapped_column(Text, default="")
    state: Mapped[str] = mapped_column(String(20), nullable=False)
    decided_by: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    __table_args__ = (Index("ix_audit_events_created_at", "created_at"),)
