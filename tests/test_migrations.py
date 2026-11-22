"""Alembic and the models must agree, or a fresh container starts with no tables."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from alembic import command
from alembic.config import Config

from skylar_api.models import Base

ROOT = Path(__file__).resolve().parents[1]


def test_migrations_create_the_same_tables_as_the_models(
    tmp_path: Path, monkeypatch: object
) -> None:
    database_path = tmp_path / "migrated.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{database_path.as_posix()}")  # type: ignore[attr-defined]

    config = Config(str(ROOT / "apps" / "api" / "alembic.ini"))
    command.upgrade(config, "head")

    with sqlite3.connect(database_path) as connection:
        rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()

    migrated = {row[0] for row in rows} - {"alembic_version"}
    assert migrated == set(Base.metadata.tables)
