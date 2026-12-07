"""Phase 10.6: agent runs.

Revision ID: 0005_runs
Revises: 0004_phase10
Create Date: 2026-12-07

One row per agent run: the counts as columns, the names and lists as JSON so SQLite
and PostgreSQL take the same path. `task_id` points at the board and becomes NULL if
the task is removed, because the run's cost and errors outlive the task's title.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005_runs"
down_revision: str | None = "0004_phase10"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "runs",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("agent", sa.String(length=32), nullable=False),
        sa.Column(
            "task_id",
            sa.String(length=32),
            sa.ForeignKey("tasks.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="running"),
        sa.Column("steps", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("turns", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tokens_in", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tokens_out", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("cost_usd", sa.Float(), nullable=False, server_default="0"),
        sa.Column("ttft_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tools", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("memory_read", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("memory_written", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("errors", sa.Text(), nullable=False, server_default="[]"),
        sa.Column(
            "started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_runs_agent", "runs", ["agent"])
    op.create_index("ix_runs_status", "runs", ["status"])
    op.create_index("ix_runs_task_id", "runs", ["task_id"])


def downgrade() -> None:
    op.drop_index("ix_runs_task_id", table_name="runs")
    op.drop_index("ix_runs_status", table_name="runs")
    op.drop_index("ix_runs_agent", table_name="runs")
    op.drop_table("runs")
