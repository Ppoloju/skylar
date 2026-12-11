"""Phase 11.2: one copy of the database holds the documents, and a restore brings them back.

The script is loaded the way `test_searxng_script.py` loads its script, because
`scripts/` is not a package. The test writes a memory and a document into a real
SQLite database, backs it up, restores into a second file, and reads both rows out
of the restored copy. A tampered copy fails the hash check and cannot be restored,
and a second restore over an existing file needs `--force`.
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


def test_a_backup_restores_the_memories_and_the_documents(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))

    folder = tmp_path / "backup"
    manifest = script.backup(folder, database_url=_url(source_db))

    assert manifest["database"]["kind"] == "sqlite"
    assert (folder / script.MANIFEST).is_file()
    assert script.verify(folder) == manifest

    restored = tmp_path / "restored.db"
    target = script.restore(folder, database_url=_url(restored))

    assert target == restored
    memories, documents = asyncio.run(_read(restored))
    assert memories == ["Aurora ships in May."]
    assert documents == ["plan.pdf"]


def test_a_changed_copy_fails_the_hash_check(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    script.backup(folder, database_url=_url(source_db))
    (folder / "database.db").write_bytes(b"not the same bytes")

    with pytest.raises(ValueError, match="sha256"):
        script.restore(folder, database_url=_url(tmp_path / "restored.db"))


def test_a_restore_will_not_overwrite_without_force(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    script.backup(folder, database_url=_url(source_db))
    existing = tmp_path / "existing.db"
    existing.write_bytes(b"keep me")

    with pytest.raises(FileExistsError, match="already exists"):
        script.restore(folder, database_url=_url(existing), force=False)

    assert existing.read_bytes() == b"keep me"
    script.restore(folder, database_url=_url(existing), force=True)
    memories, _ = asyncio.run(_read(existing))
    assert memories == ["Aurora ships in May."]


def test_the_manifest_names_where_documents_live(tmp_path: Path) -> None:
    script = _script()
    source_db = tmp_path / "source.db"
    import asyncio

    asyncio.run(_seed(source_db))
    folder = tmp_path / "backup"
    script.backup(folder, database_url=_url(source_db))

    manifest: dict[str, Any] = json.loads((folder / script.MANIFEST).read_text("utf-8"))
    assert "documents" in manifest and "database" in manifest["documents"]
    assert script.main(["verify", "--from", str(folder)]) == 0
