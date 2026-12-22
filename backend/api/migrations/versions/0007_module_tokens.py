"""Central module token rotation and audit path.

Revision ID: 0007_module_tokens
Revises: 0006_device_tokens
Create Date: 2026-12-22

Each row stores only the SHA-256 hash of a module token. Rotation adds a new
active hash and marks older active hashes as retiring; revoke marks one row
revoked. The plain active token lives in the ignored runtime token file.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007_module_tokens"
down_revision: str | None = "0006_device_tokens"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "module_tokens",
        sa.Column("id", sa.String(length=32), primary_key=True),
        sa.Column("module_id", sa.String(length=64), nullable=False),
        sa.Column("label", sa.String(length=80), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="active"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("module_id", "label", name="uq_module_tokens_module_label"),
    )
    op.create_index("ix_module_tokens_module_id", "module_tokens", ["module_id"])
    op.create_index("ix_module_tokens_token_hash", "module_tokens", ["token_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_module_tokens_token_hash", table_name="module_tokens")
    op.drop_index("ix_module_tokens_module_id", table_name="module_tokens")
    op.drop_table("module_tokens")
