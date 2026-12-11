#!/usr/bin/env python
"""Phase 11.2: back up the database and restore it somewhere else.

One database holds conversations, memories, audit events, uploaded documents and
their chunks, so one copy of it is the whole of SKYLAR's data. For SQLite the copy
is made with `sqlite3.Connection.backup`, which is safe while the API is running.
For PostgreSQL it is `pg_dump --format=custom`.

A backup folder holds the copy and a `manifest.json` with its name, size, sha256
and the time it was made. `restore` checks the hash first and refuses to overwrite
an existing database unless `--force` is given.

    uv run python scripts/backup.py backup
    uv run python scripts/backup.py verify --from backups/skylar-20261211-160000
    uv run python scripts/backup.py restore --from backups/skylar-20261211-160000 \\
        --database-url sqlite+aiosqlite:///data/restored.db
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BACKUPS = ROOT / "backups"
MANIFEST = "manifest.json"
VERSION = 1

_SQLITE_PREFIXES = ("sqlite+aiosqlite:///", "sqlite:///")


def default_database_url() -> str:
    """The URL the app would use: `DATABASE_URL`, else the SQLite file it names."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if url:
        return url
    path = os.environ.get("SKYLAR_DATABASE", "").strip() or str(ROOT / "data" / "skylar.db")
    return f"sqlite+aiosqlite:///{Path(path).as_posix()}"


def sqlite_path(url: str) -> Path | None:
    """The file behind a SQLite URL, or None when the URL is another database."""
    for prefix in _SQLITE_PREFIXES:
        if url.startswith(prefix):
            raw = url[len(prefix) :]
            # `sqlite:///C:/x.db` has one leading slash too many for a drive path.
            return Path(raw.lstrip("/") if raw[:1] == "/" and ":" in raw[:3] else raw)
    return None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _stamp() -> str:
    return datetime.now(UTC).strftime("%Y%m%d-%H%M%S")


def _copy_sqlite(source: Path, destination: Path) -> None:
    """A consistent copy through SQLite's own backup API, not a plain file copy."""
    with sqlite3.connect(source) as reader, sqlite3.connect(destination) as writer:
        reader.backup(writer)


def backup(destination: Path | None = None, *, database_url: str | None = None) -> dict[str, Any]:
    """Copy the database into a new folder and write its manifest."""
    url = database_url or default_database_url()
    folder = destination or BACKUPS / f"skylar-{_stamp()}"
    folder.mkdir(parents=True, exist_ok=False)
    path = sqlite_path(url)
    if path is not None:
        if not path.is_file():
            raise FileNotFoundError(f"no database at {path}")
        target = folder / "database.db"
        _copy_sqlite(path, target)
        kind = "sqlite"
    else:
        if shutil.which("pg_dump") is None:
            shutil.rmtree(folder, ignore_errors=True)
            raise RuntimeError(
                "DATABASE_URL is not SQLite and pg_dump is not on PATH; install the "
                "PostgreSQL client tools to back up this database"
            )
        target = folder / "database.dump"
        subprocess.run(
            ["pg_dump", "--format=custom", f"--file={target}", url],
            check=True,
            capture_output=True,
        )
        kind = "postgresql"
    manifest: dict[str, Any] = {
        "version": VERSION,
        "created_at": datetime.now(UTC).isoformat(),
        "database": {
            "kind": kind,
            "file": target.name,
            "bytes": target.stat().st_size,
            "sha256": _sha256(target),
        },
        "documents": "stored in the database, so this copy holds them too",
    }
    (folder / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify(source: Path) -> dict[str, Any]:
    """Read the manifest and check the copy still matches its hash."""
    manifest_path = source / MANIFEST
    if not manifest_path.is_file():
        raise FileNotFoundError(f"{source} has no {MANIFEST}; is it a SKYLAR backup?")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    data = manifest.get("database", {})
    target = source / str(data.get("file", ""))
    if not target.is_file():
        raise FileNotFoundError(f"the backup's {data.get('file')!r} is missing")
    if _sha256(target) != data.get("sha256"):
        raise ValueError(f"{target.name} does not match the sha256 in the manifest")
    return manifest


def restore(
    source: Path,
    *,
    database_url: str | None = None,
    force: bool = False,
) -> Path:
    """Put the backup back where the URL points, or somewhere else with `database_url`."""
    manifest = verify(source)
    backup_file = source / str(manifest["database"]["file"])
    url = database_url or default_database_url()
    path = sqlite_path(url)
    if path is not None:
        if path.exists() and not force:
            raise FileExistsError(f"{path} already exists; pass --force to replace it")
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(backup_file, path)
        return path
    if shutil.which("pg_restore") is None:
        raise RuntimeError("this is a PostgreSQL backup and pg_restore is not on PATH")
    command = ["pg_restore", "--clean", "--if-exists", f"--dbname={url}", str(backup_file)]
    subprocess.run(command, check=True, capture_output=True)
    return Path(url)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    make = sub.add_parser("backup", help="copy the database into a new folder")
    make.add_argument("--to", type=Path, default=None)
    make.add_argument("--database-url", default=None)

    check = sub.add_parser("verify", help="check a backup's manifest and hash")
    check.add_argument("--from", dest="source", type=Path, required=True)

    put = sub.add_parser("restore", help="put a backup back")
    put.add_argument("--from", dest="source", type=Path, required=True)
    put.add_argument("--database-url", default=None)
    put.add_argument("--force", action="store_true")

    options = parser.parse_args(argv)
    if options.command == "backup":
        folder = options.to or BACKUPS / f"skylar-{_stamp()}"
        manifest = backup(folder, database_url=options.database_url)
        print(f"backup: {folder}")
        print(
            f"  {manifest['database']['kind']} {manifest['database']['file']}, "
            f"{manifest['database']['bytes']} bytes"
        )
        print(f"  sha256 {manifest['database']['sha256']}")
        return 0
    if options.command == "verify":
        manifest = verify(options.source)
        print(f"verified: {options.source} ({manifest['database']['kind']})")
        return 0
    target = restore(options.source, database_url=options.database_url, force=options.force)
    print(f"restored: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
