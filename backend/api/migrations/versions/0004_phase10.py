"""Phase 10.4: the task board.

Revision ID: 0004_phase10
Revises: 0003_documents
Create Date: 2026-12-07

`checked_out_by_run` is the database lock: one conditional UPDATE sets it only
while it is NULL, so two runs racing for one task cannot both win. `parent_task`
is a self-reference with depth 2 enforced by the API, and `ON DELETE SET NULL` so
removing a parent never deletes the work its children still need.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_phase10"
down_revision: str | None = "0003_documents"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "tasks",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("assigned_agent", sa.String(length=32), nullable=False),
        sa.Column("created_by", sa.String(length=64), nullable=False),
        sa.Column(
            "parent_task",
            sa.String(length=32),
            sa.ForeignKey("tasks.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="open"),
        sa.Column("result_summary", sa.Text(), nullable=False, server_default=""),
        sa.Column("memory_refs", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("checked_out_by_run", sa.String(length=64), nullable=True),
        sa.Column("locked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status_version", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_tasks_status", "tasks", ["status"])
    op.create_index("ix_tasks_assigned_agent", "tasks", ["assigned_agent"])


def downgrade() -> None:
    op.drop_index("ix_tasks_assigned_agent", table_name="tasks")
    op.drop_index("ix_tasks_status", table_name="tasks")
    op.drop_table("tasks")
