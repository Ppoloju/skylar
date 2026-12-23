"""PostgreSQL parity: migrations and backup/restore against a real server.

These tests run only when `SKYLAR_TEST_DATABASE_URL` (or `DATABASE_URL`) points at
a PostgreSQL server and `pg_dump`/`pg_restore` are on PATH. The rest of the suite
uses `tests/conftest.py` to hit the same server when that variable is set.
"""

from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, select
from support import prepare_database

from core.module_tokens import hash_module_token, read_runtime_token
from memory import HashingEmbedder, MemoryService
from skylar_api.db import Database
from skylar_api.models import Base, ModuleTokenRow
from skylar_api.modules.tokens import ModuleTokenService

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
def test_module_tokens_migration_rotation_and_revocation_on_postgresql(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asyncio.run(_drop_everything(URL))
    monkeypatch.setenv("DATABASE_URL", URL)
    config = Config(str(ROOT / "api" / "alembic.ini"))
    command.upgrade(config, "head")

    async def shape() -> dict[str, object]:
        database = Database(URL)
        try:
            async with database.engine.connect() as connection:

                def read(sync_connection: object) -> dict[str, object]:
                    inspector = inspect(sync_connection)
                    return {
                        "columns": {
                            column["name"] for column in inspector.get_columns("module_tokens")
                        },
                        "primary_key": inspector.get_pk_constraint("module_tokens")[
                            "constrained_columns"
                        ],
                        "indexes": {
                            index["name"]: bool(index["unique"])
                            for index in inspector.get_indexes("module_tokens")
                        },
                        "uniques": [
                            set(constraint["column_names"])
                            for constraint in inspector.get_unique_constraints("module_tokens")
                        ],
                    }

                return await connection.run_sync(read)
        finally:
            await database.dispose()

    migrated = asyncio.run(shape())
    assert migrated["columns"] == {
        "id",
        "module_id",
        "label",
        "token_hash",
        "status",
        "created_at",
        "revoked_at",
    }
    assert migrated["primary_key"] == ["id"]
    indexes = migrated["indexes"]
    assert isinstance(indexes, dict)
    assert indexes.get("ix_module_tokens_module_id") is False
    assert indexes.get("ix_module_tokens_token_hash") is True
    uniques = migrated["uniques"]
    assert isinstance(uniques, list)
    assert {"module_id", "label"} in uniques

    command.downgrade(config, "0006_device_tokens")
    assert "module_tokens" not in asyncio.run(_table_names(URL))
    command.upgrade(config, "head")
    assert "module_tokens" in asyncio.run(_table_names(URL))

    token_dir = tmp_path / "tokens"

    async def exercise() -> tuple[str, str, dict[str, str], list[dict[str, object]]]:
        database = Database(URL)
        service = ModuleTokenService(database, token_dir)
        try:
            first = await service.rotate("m12", "pg-1")
            token1 = read_runtime_token(token_dir, "m12")
            assert token1
            assert first["token_hash"] == hash_module_token(token1)
            with pytest.raises(ValueError, match="already exists"):
                await service.rotate("m12", "pg-1")

            second = await service.rotate("m12", "pg-2")
            token2 = read_runtime_token(token_dir, "m12")
            assert token2 and token2 != token1
            assert second["token_hash"] == hash_module_token(token2)
            rows = await service.list_tokens("m12")
            assert {(row["label"], row["status"]) for row in rows} == {
                ("pg-1", "retiring"),
                ("pg-2", "active"),
            }

            await service.revoke("m12", "pg-1")
            assert read_runtime_token(token_dir, "m12") == token2
            async with database.sessions() as session:
                after_first = list((await session.scalars(select(ModuleTokenRow))).all())
            retired = next(row for row in after_first if row.label == "pg-1")
            assert retired.status == "revoked"
            assert retired.revoked_at is not None

            await service.revoke("m12", "pg-2")
            assert read_runtime_token(token_dir, "m12") == ""
            async with database.sessions() as session:
                stored = list((await session.scalars(select(ModuleTokenRow))).all())
            assert len(stored) == 2
            assert {row.status for row in stored} == {"revoked"}
            assert {row.token_hash for row in stored} == {
                hash_module_token(token1),
                hash_module_token(token2),
            }
            events = await service.audit()
            return (
                token1,
                token2,
                {"first": first["token_hash"], "second": second["token_hash"]},
                events,
            )
        finally:
            await database.dispose()

    token1, token2, hashes, events = asyncio.run(exercise())
    assert [event["tool"] for event in events] == [
        "module.token.revoke",
        "module.token.revoke",
        "module.token.rotate",
        "module.token.rotate",
    ]
    dumped = json.dumps(events)
    for secret in (token1, token2, hashes["first"], hashes["second"]):
        assert secret not in dumped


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
