"""PostgreSQL parity: migrations and backup/restore against a real server.

These tests run only when `SKYLAR_TEST_DATABASE_URL` (or `DATABASE_URL`) points at
a PostgreSQL server and `pg_dump`/`pg_restore` are on PATH. The rest of the suite
uses `tests/conftest.py` to hit the same server when that variable is set.
"""

from __future__ import annotations

import asyncio
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from support import prepare_database

from memory import HashingEmbedder, MemoryService
from skylar_api.db import Database
from skylar_api.models import Base

ROOT = Path(__file__).resolve().parents[1]
URL = os.environ.get("SKYLAR_TEST_DATABASE_URL") or os.environ.get("DATABASE_URL", "")
PASSPHRASE = "a-test-passphrase-for-backups"

needs_postgres = pytest.mark.skipif(
    not URL.startswith("postgres"),
    reason="set SKYLAR_TEST_DATABASE_URL or DATABASE_URL to a PostgreSQL URL",
)


def _backup_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("backup_script", ROOT / "scripts" / "backup.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


async def _drop_everything(url: str) -> None:
    from sqlalchemy import text

    database = Database(url)
    try:
        async with database.engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
            await connection.execute(text("DROP TABLE IF EXISTS alembic_version"))
    finally:
        await database.dispose()


async def _table_names(url: str) -> set[str]:
    database = Database(url)
    try:
        async with database.engine.connect() as connection:
            names = await connection.run_sync(lambda conn: set(inspect(conn).get_table_names()))
            return set(names)
    finally:
        await database.dispose()


@needs_postgres
def test_migrations_create_the_same_tables_as_the_models_on_postgresql(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asyncio.run(_drop_everything(URL))
    monkeypatch.setenv("DATABASE_URL", URL)

    config = Config(str(ROOT / "api" / "alembic.ini"))
    command.upgrade(config, "head")

    migrated = asyncio.run(_table_names(URL)) - {"alembic_version"}
    assert migrated == set(Base.metadata.tables)


@needs_postgres
def test_an_encrypted_backup_restores_memories_and_documents_on_postgresql(
    tmp_path: Path,
) -> None:
    script = _backup_script()

    async def seed() -> None:
        await _drop_everything(URL)
        await prepare_database(URL)
        database = Database(URL)
        try:
            memories = MemoryService(database, HashingEmbedder())
            await memories.remember("Aurora ships in May.", scope="user", writer="user")
            await database.insert_document(
                name="plan.pdf",
                kind="pdf",
                sha256="0" * 64,
                size=120,
                pages=1,
                chunks=[(1, "The launch is 3 March.", [0.5, 0.5])],
            )
        finally:
            await database.dispose()

    async def read() -> tuple[list[str], list[str]]:
        database = Database(URL)
        try:
            memories = await database.list_memories(limit=10)
            documents = await database.list_documents()
            return [row.text for row in memories], [row.name for row in documents]
        finally:
            await database.dispose()

    async def change() -> None:
        database = Database(URL)
        try:
            await database.insert_document(
                name="extra.pdf",
                kind="pdf",
                sha256="1" * 64,
                size=10,
                pages=1,
                chunks=[(1, "This must vanish on restore.", [0.1, 0.1])],
            )
        finally:
            await database.dispose()

    asyncio.run(seed())
    folder = tmp_path / "backup"
    manifest = script.backup(folder, database_url=URL, passphrase=PASSPHRASE)

    assert manifest["database"]["kind"] == "postgresql"
    assert manifest["database"]["file"] == "database.dump.enc"
    assert manifest["database"]["cipher"]["name"] == "aes-256-gcm"
    assert script.verify(folder, PASSPHRASE) == manifest

    asyncio.run(change())
    assert "extra.pdf" in asyncio.run(read())[1]

    script.restore(folder, database_url=URL, passphrase=PASSPHRASE, force=True)

    memories, documents = asyncio.run(read())
    assert memories == ["Aurora ships in May."]
    assert documents == ["plan.pdf"]
