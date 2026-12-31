"""Phase 11.2 and task 7: one encrypted copy holds the documents, and a restore brings them back.

The script is loaded the way `test_searxng_script.py` loads its script, because
`scripts/` is not a package. The test writes a memory and a document into a real
SQLite database, backs it up with a passphrase, restores into a second file, and
reads both rows out of the restored copy. The stored file holds ciphertext, not a
readable database. A tampered copy fails the hash check and cannot be restored, a
wrong passphrase cannot open the file, and a backup with no passphrase is refused
unless a plain copy is asked for on purpose.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from support import prepare_database

from memory import HashingEmbedder, MemoryService
from skylar_api.db import Database

ROOT = Path(__file__).resolve().parents[1]
PASSPHRASE = "a-test-passphrase-for-backups"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("backup_script", ROOT / "scripts" / "backup.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _url(path: Path) -> str:
    return f"sqlite+aiosqlite:///{path.as_posix()}"


async def _seed(path: Path) -> None:
    url = _url(path)
    await prepare_database(url)
    database = Database(url)
    try:
        memories = MemoryService(database, HashingEmbedder())
        await memories.remember("Aurora ships in May.", scope="shared", writer="user")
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


async def _read(path: Path) -> tuple[list[str], list[str]]:
    database = Database(_url(path))
    try:
        memories = await database.list_memories(limit=10)
        documents = await database.list_documents()
        return [row.text for row in memories], [row.name for row in documents]
    finally:
        await database.dispose()


def test_the_postgres_url_drops_the_sqlalchemy_driver_for_pg_dump() -> None:
    script = _script()

    assert (
        script.postgres_cli_url("postgresql+asyncpg://user:pw@127.0.0.1:5432/skylar")
        == "postgresql://user:pw@127.0.0.1:5432/skylar"
    )
    assert script.postgres_cli_url("postgresql://u@host/db") == "postgresql://u@host/db"


def test_postgres_restore_retries_without_transaction_timeout_for_newer_pg_dump(
    tmp_path: Path, monkeypatch: Any
) -> None:
    import subprocess

    script = _script()
    dump = tmp_path / "database.dump"
    dump.write_bytes(b"dump")
    calls: list[tuple[list[str], dict[str, Any]]] = []

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        calls.append((list(command), kwargs))
        if command[0] == "pg_restore" and "--file=-" in command:
            output = (
                b"SET statement_timeout = 0;\nSET transaction_timeout = 0;\nCREATE TABLE x ();\n"
            )
            return subprocess.CompletedProcess(command, 0, stdout=output, stderr=b"")
        if command[0] == "pg_restore":
            error = b'ERROR: unrecognized configuration parameter "transaction_timeout"'
            return subprocess.CompletedProcess(command, 1, stdout=b"", stderr=error)
        assert kwargs["input"].startswith(b"SET statement_timeout")
        return subprocess.CompletedProcess(command, 0, stdout=b"", stderr=b"")

    monkeypatch.setattr(
        script.shutil, "which", lambda name: "/usr/bin/psql" if name == "psql" else None
    )
    monkeypatch.setattr(script.subprocess, "run", fake_run)
    script._restore_postgres("postgresql://u@host/db", dump)

    assert [call[0][0] for call in calls] == ["pg_restore", "pg_restore", "psql"]
    sql = calls[2][1]["input"].decode("utf-8")
    assert "SET statement_timeout = 0;" in sql
    assert "transaction_timeout" not in sql
    assert "CREATE TABLE x ();" in sql


def test_an_encrypted_backup_restores_the_memories_and_the_documents(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))

    folder = tmp_path / "backup"
    manifest = script.backup(
        folder,
        database_url=_url(source_db),
        passphrase=PASSPHRASE,
        modules_root=tmp_path / "modules",
    )

    assert manifest["database"]["kind"] == "sqlite"
    assert manifest["database"]["file"] == "database.db.enc"
    assert manifest["database"]["cipher"]["name"] == "aes-256-gcm"
    assert (folder / script.MANIFEST).is_file()
    assert script.verify(folder, PASSPHRASE) == manifest

    restored = tmp_path / "restored.db"
    target = script.restore(
        folder,
        database_url=_url(restored),
        passphrase=PASSPHRASE,
        modules_root=tmp_path / "modules",
    )

    assert target == restored
    memories, documents = asyncio.run(_read(restored))
    assert memories == ["Aurora ships in May."]
    assert documents == ["plan.pdf"]


def test_the_backup_folder_holds_no_readable_database(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    manifest = script.backup(
        folder,
        database_url=_url(source_db),
        passphrase=PASSPHRASE,
        modules_root=tmp_path / "modules",
    )

    assert not (folder / "database.db").exists()
    assert sorted(path.name for path in folder.iterdir()) == ["database.db.enc", script.MANIFEST]
    stored = (folder / manifest["database"]["file"]).read_bytes()
    assert stored.startswith(script.MAGIC)
    # A SQLite file starts with these bytes; an encrypted copy must not.
    assert b"SQLite format 3" not in stored


def test_a_backup_without_a_passphrase_is_refused(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"

    with pytest.raises(RuntimeError, match="unencrypted"):
        script.backup(folder, database_url=_url(source_db))

    assert not folder.exists()


def test_a_plain_copy_is_written_only_when_asked_for(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    manifest = script.backup(
        folder,
        database_url=_url(source_db),
        encrypt=False,
        modules_root=tmp_path / "modules",
    )
    assert manifest["database"]["cipher"] is None
    assert manifest["database"]["file"] == "database.db"
    restored = tmp_path / "restored.db"
    script.restore(folder, database_url=_url(restored), modules_root=tmp_path / "modules")
    memories, _ = asyncio.run(_read(restored))
    assert memories == ["Aurora ships in May."]


def test_a_wrong_passphrase_cannot_be_restored(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    script.backup(folder, database_url=_url(source_db), passphrase=PASSPHRASE)

    with pytest.raises(ValueError, match="passphrase"):
        script.restore(
            folder,
            database_url=_url(tmp_path / "restored.db"),
            passphrase="the wrong passphrase",
        )

    assert not (tmp_path / "restored.db").exists()


def test_a_changed_copy_fails_the_hash_check(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    manifest = script.backup(
        folder,
        database_url=_url(source_db),
        passphrase=PASSPHRASE,
        modules_root=tmp_path / "modules",
    )
    (folder / manifest["database"]["file"]).write_bytes(b"not the same bytes")

    with pytest.raises(ValueError, match="sha256"):
        script.restore(folder, database_url=_url(tmp_path / "restored.db"), passphrase=PASSPHRASE)


def test_a_restore_will_not_overwrite_without_force(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    script.backup(
        folder,
        database_url=_url(source_db),
        passphrase=PASSPHRASE,
        modules_root=tmp_path / "modules",
    )
    existing = tmp_path / "existing.db"
    existing.write_bytes(b"keep me")

    with pytest.raises(FileExistsError, match="already exists"):
        script.restore(
            folder,
            database_url=_url(existing),
            force=False,
            passphrase=PASSPHRASE,
            modules_root=tmp_path / "modules",
        )

    assert existing.read_bytes() == b"keep me"
    script.restore(
        folder,
        database_url=_url(existing),
        force=True,
        passphrase=PASSPHRASE,
        modules_root=tmp_path / "modules",
    )
    memories, _ = asyncio.run(_read(existing))
    assert memories == ["Aurora ships in May."]


def test_module_data_is_backed_up_and_restored(tmp_path: Path, monkeypatch: Any) -> None:
    script = _script()
    monkeypatch.setattr(script, "ROOT", tmp_path / "backend")
    module_data = tmp_path / "modules" / "m12" / "data"
    module_data.mkdir(parents=True)
    (module_data / "config.json").write_text('{"ok": true}', encoding="utf-8")
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    manifest = script.backup(folder, database_url=_url(source_db), passphrase=PASSPHRASE)
    assert "m12" in manifest["modules"]
    restored_db = tmp_path / "restored.db"
    restored_modules = tmp_path / "restored-modules"
    script.restore(
        folder,
        database_url=_url(restored_db),
        passphrase=PASSPHRASE,
        modules_root=restored_modules,
    )
    assert (restored_modules / "m12" / "data" / "config.json").read_text("utf-8") == '{"ok": true}'
    with pytest.raises(FileExistsError):
        script.restore(
            folder,
            database_url=_url(tmp_path / "another.db"),
            passphrase=PASSPHRASE,
            modules_root=restored_modules,
        )
    script.restore(
        folder,
        database_url=_url(tmp_path / "third.db"),
        passphrase=PASSPHRASE,
        modules_root=restored_modules,
        force=True,
    )


def test_the_manifest_names_where_documents_live(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    script.backup(folder, database_url=_url(source_db), passphrase=PASSPHRASE)

    manifest: dict[str, Any] = json.loads((folder / script.MANIFEST).read_text("utf-8"))
    assert "documents" in manifest and "database" in manifest["documents"]
    assert script.main(["verify", "--from", str(folder)]) == 0
