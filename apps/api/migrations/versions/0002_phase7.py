"""Phase 7 memory: the scoped `memories` table and which memories answered.

Revision ID: 0002_phase7
Revises: 0001_phase4
Create Date: 2026-11-24

Embeddings are stored as JSON text, not a pgvector column: ADR-015 records why
one code path for SQLite and PostgreSQL is worth more than an ANN index for a
single person's corpus. The column is still `embedding`, so moving the search
into SQL later does not rename anything a user sees.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_phase7"
down_revision: str | None = "0001_phase4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "memories",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("scope", sa.String(length=64), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("source", sa.String(length=200), nullable=False, server_default="user"),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="active"),
        sa.Column("untrusted", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("supersedes_id", sa.String(length=32), nullable=True),
        sa.Column("embedding", sa.Text(), nullable=False, server_default="[]"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_memories_scope", "memories", ["scope"])
    op.create_index("ix_memories_status", "memories", ["status"])

    # Which memories were consulted for an answer, kept as a snapshot so editing
    # a memory later never rewrites the history of what the reply was based on.
    op.add_column(
        "messages",
        sa.Column("memories_used", sa.Text(), nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    op.drop_column("messages", "memories_used")
    op.drop_index("ix_memories_status", table_name="memories")
    op.drop_index("ix_memories_scope", table_name="memories")
    op.drop_table("memories")
