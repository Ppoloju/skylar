#!/usr/bin/env python
"""Phase 11.2 and hardening task 7: back up the database, encrypted, and restore it.

One database holds conversations, memories, audit events, uploaded documents and
their chunks, so one copy of it is the whole of SKYLAR's data. For SQLite the copy
is made with `sqlite3.Connection.backup`, which is safe while the API is running.
For PostgreSQL it is `pg_dump --format=custom`.

The copy is encrypted with AES-256-GCM before it is written. The key comes from
the passphrase through `hashlib.scrypt` and a random salt, so the folder holds no
readable database bytes and the passphrase is never stored. A backup without a
passphrase is refused; `--no-encrypt` writes a plain copy on purpose and says so
in the output.

The passphrase comes from `SKYLAR_BACKUP_PASSPHRASE` or a typed prompt, never from
an argument, because an argument is visible in the process list and the shell
history.

A backup folder holds the copy and a `manifest.json` with its name, size, the
sha256 of the bytes on disk, the sha256 of the database inside, the cipher and the
time it was made. `restore` checks the stored bytes, decrypts, checks the database
hash, and refuses to overwrite an existing file unless `--force` is given.

    set SKYLAR_BACKUP_PASSPHRASE=...        (or type it when asked)
    uv run python scripts/backup.py backup
    uv run python scripts/backup.py verify --from backups/skylar-20261211-160000
    uv run python scripts/backup.py restore --from backups/skylar-20261211-160000 \\
        --database-url sqlite+aiosqlite:///data/restored.db
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parents[1]
BACKUPS = ROOT / "backups"
MANIFEST = "manifest.json"
VERSION = 2

# The bytes at the start of every encrypted backup, so a plain file is refused
# instead of being read as ciphertext.
MAGIC = b"SKYLARBAK1"
SALT_SIZE = 16
NONCE_SIZE = 12
# scrypt's cost: about 0.1 s on this laptop, enough to make guessing slow.
KDF_N = 2**14
KDF_R = 8
KDF_P = 1
CIPHER_NAME = "aes-256-gcm"
PASSPHRASE_ENV = "SKYLAR_BACKUP_PASSPHRASE"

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
            # A drive path can arrive as `/C:/x.db`; drop that one extra slash.
            if raw.startswith("/") and raw[2:3] == ":":
                raw = raw[1:]
            return Path(raw)
    return None


def postgres_cli_url(url: str) -> str:
    """The URL pg_dump and pg_restore understand: drop SQLAlchemy's `+asyncpg`."""
    for prefix in ("postgresql+", "postgres+"):
        if url.startswith(prefix):
            _, _, rest = url.partition("://")
            return f"postgresql://{rest}"
    return url


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _stamp() -> str:
    return datetime.now(UTC).strftime("%Y%m%d-%H%M%S")


def _copy_sqlite(source: Path, destination: Path) -> None:
    """A consistent copy through SQLite's own backup API, not a plain file copy."""
    # `closing` matters on Windows: the file stays locked while a connection is open.
    with (
        closing(sqlite3.connect(source)) as reader,
        closing(sqlite3.connect(destination)) as writer,
    ):
        reader.backup(writer)


def _derive_key(passphrase: str, salt: bytes) -> bytes:
    """A 32-byte key from the passphrase and the file's own random salt."""
    return hashlib.scrypt(
        passphrase.encode("utf-8"), salt=salt, n=KDF_N, r=KDF_R, p=KDF_P, dklen=32
    )


def encrypt_bytes(data: bytes, passphrase: str | None) -> bytes:
    """Seal the database bytes: magic, salt, nonce, then the ciphertext and its tag."""
    if not passphrase:
        raise ValueError("a passphrase is needed to encrypt a backup")
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    sealed = AESGCM(_derive_key(passphrase, salt)).encrypt(nonce, data, MAGIC)
    return MAGIC + salt + nonce + sealed


def decrypt_bytes(data: bytes, passphrase: str | None) -> bytes:
    """Open an encrypted backup, or say why it cannot be opened."""
    if not passphrase:
        raise ValueError("this backup is encrypted; a passphrase is needed")
    header = len(MAGIC) + SALT_SIZE + NONCE_SIZE
    if not data.startswith(MAGIC) or len(data) <= header:
        raise ValueError("this is not a SKYLAR encrypted backup")
    salt = data[len(MAGIC) : len(MAGIC) + SALT_SIZE]
    nonce = data[len(MAGIC) + SALT_SIZE : header]
    try:
        return AESGCM(_derive_key(passphrase, salt)).decrypt(nonce, data[header:], MAGIC)
    except InvalidTag as error:
        raise ValueError("wrong passphrase, or the file has changed") from error


def backup(
    destination: Path | None = None,
    *,
    database_url: str | None = None,
    passphrase: str | None = None,
    encrypt: bool = True,
    modules_root: Path | None = None,
) -> dict[str, Any]:
    """Copy the database into a new folder, encrypted, and write its manifest."""
    url = database_url or default_database_url()
    folder = destination or BACKUPS / f"skylar-{_stamp()}"
    if encrypt and not passphrase:
        raise RuntimeError(
            f"refusing to write an unencrypted backup: set {PASSPHRASE_ENV}, or pass "
            "--no-encrypt to write a plain copy on purpose"
        )
    folder.mkdir(parents=True, exist_ok=False)
    source = sqlite_path(url)
    name = "database.db" if source is not None else "database.dump"
    plain = folder / f".work-{name}"
    target = folder / (f"{name}.enc" if encrypt else name)
    try:
        if source is not None:
            if not source.is_file():
                raise FileNotFoundError(f"no database at {source}")
            _copy_sqlite(source, plain)
            kind = "sqlite"
        else:
            if shutil.which("pg_dump") is None:
                raise RuntimeError(
                    "DATABASE_URL is not SQLite and pg_dump is not on PATH; install the "
                    "PostgreSQL client tools to back up this database"
                )
            subprocess.run(
                ["pg_dump", "--format=custom", f"--file={plain}", postgres_cli_url(url)],
                check=True,
                capture_output=True,
            )
            kind = "postgresql"
        data = plain.read_bytes()
        database_sha = _sha256(data)
        if encrypt:
            data = encrypt_bytes(data, passphrase)
        target.write_bytes(data)
        plain.unlink()
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    modules: dict[str, dict[str, str]] = {}
    root = modules_root or (ROOT.parent / "modules")
    if root.is_dir():
        for module_dir in sorted(root.iterdir()):
            data_dir = module_dir / "data"
            if not data_dir.is_dir():
                continue
            copied: dict[str, str] = {}
            for path in sorted(data_dir.rglob("*")):
                if path.is_file():
                    relative = path.relative_to(data_dir).as_posix()
                    destination = folder / "modules" / module_dir.name / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, destination)
                    copied[relative] = _sha256(path.read_bytes())
            if copied:
                modules[module_dir.name] = copied
    manifest: dict[str, Any] = {
        "version": VERSION,
        "created_at": datetime.now(UTC).isoformat(),
        "database": {
            "kind": kind,
            "file": target.name,
            "bytes": target.stat().st_size,
            # The bytes on disk, which are ciphertext when the copy is encrypted.
            "sha256": _sha256(target.read_bytes()),
            # The database inside, so a restore also proves it opened the right copy.
            "database_sha256": database_sha,
            "cipher": (
                {"name": CIPHER_NAME, "kdf": "scrypt", "n": KDF_N, "r": KDF_R, "p": KDF_P}
                if encrypt
                else None
            ),
        },
        "documents": "stored in the database, so this copy holds them too",
        "modules": modules,
    }
    (folder / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def _manifest(source: Path) -> dict[str, Any]:
    """Read a backup's manifest without opening the copy."""
    path = source / MANIFEST
    if not path.is_file():
        raise FileNotFoundError(f"{source} has no {MANIFEST}; is it a SKYLAR backup?")
    manifest: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return manifest


def verify(source: Path, passphrase: str | None = None) -> dict[str, Any]:
    """Check the stored bytes against the manifest, and the database inside if opened."""
    manifest = _manifest(source)
    data = manifest.get("database", {})
    target = source / str(data.get("file", ""))
    if not target.is_file():
        raise FileNotFoundError(f"the backup's {data.get('file')!r} is missing")
    stored = target.read_bytes()
    if _sha256(stored) != data.get("sha256"):
        raise ValueError(f"{target.name} does not match the sha256 in the manifest")
    if (
        data.get("cipher")
        and passphrase
        and _sha256(decrypt_bytes(stored, passphrase)) != data.get("database_sha256")
    ):
        raise ValueError(f"the database inside {target.name} does not match its sha256")
    for module_name, files in (manifest.get("modules") or {}).items():
        if not isinstance(files, dict):
            continue
        for relative, expected in files.items():
            path = source / "modules" / module_name / relative
            if not path.is_file():
                raise FileNotFoundError(f"module backup file is missing: {path}")
            if _sha256(path.read_bytes()) != expected:
                raise ValueError(f"module backup file does not match sha256: {relative}")
    return manifest


def restore_modules(
    source: Path,
    manifest: dict[str, Any],
    *,
    modules_root: Path | None = None,
    force: bool = False,
) -> list[Path]:
    """Put module data folders back, refusing to overwrite existing files."""
    root = modules_root or (ROOT.parent / "modules")
    restored: list[Path] = []
    for module_name, files in (manifest.get("modules") or {}).items():
        if not isinstance(files, dict):
            continue
        for relative in files:
            origin = source / "modules" / module_name / relative
            destination = root / module_name / "data" / relative
            if destination.exists() and not force:
                raise FileExistsError(f"{destination} already exists; pass --force to replace it")
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origin, destination)
            restored.append(destination)
    return restored


def _restore_postgres(target: str, dump: Path) -> None:
    """Restore a custom dump, tolerating the PG17+ transaction_timeout line on old servers."""
    command = ["pg_restore", "--clean", "--if-exists", f"--dbname={target}", str(dump)]
    result = subprocess.run(command, check=False, capture_output=True)
    if result.returncode == 0:
        return
    stderr = result.stderr if isinstance(result.stderr, bytes) else b""
    if b"transaction_timeout" not in stderr:
        raise subprocess.CalledProcessError(
            result.returncode, command, output=result.stdout, stderr=result.stderr
        )
    if shutil.which("psql") is None:
        raise RuntimeError(
            "pg_restore failed on transaction_timeout and psql is not on PATH; "
            "install PostgreSQL 16 client tools or newer"
        )
    sql = subprocess.run(
        ["pg_restore", "--clean", "--if-exists", "--file=-", str(dump)],
        check=True,
        capture_output=True,
    ).stdout
    if isinstance(sql, str):
        sql = sql.encode("utf-8")
    sql = re.sub(
        rb"^[ \t]*SET[ \t]+transaction_timeout[ \t]*=[ \t]*0;[ \t]*\r?\n?",
        b"",
        sql,
        flags=re.MULTILINE,
    )
    subprocess.run(
        ["psql", "--no-psqlrc", "--set", "ON_ERROR_STOP=1", f"--dbname={target}"],
        input=sql,
        check=True,
        capture_output=True,
    )


def restore(
    source: Path,
    *,
    database_url: str | None = None,
    force: bool = False,
    passphrase: str | None = None,
    modules_root: Path | None = None,
) -> Path:
    """Put the backup back where the URL points, or somewhere else with `database_url`."""
    manifest = verify(source, passphrase)
    data = manifest["database"]
    stored = (source / str(data["file"])).read_bytes()
    # Decrypt first, then check the hash of the database it produced.
    plain = decrypt_bytes(stored, passphrase) if data.get("cipher") else stored
    if _sha256(plain) != data.get("database_sha256"):
        raise ValueError("the database inside the backup does not match its sha256")
    url = database_url or default_database_url()
    path = sqlite_path(url)
    if path is not None:
        if path.exists() and not force:
            raise FileExistsError(f"{path} already exists; pass --force to replace it")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(plain)
        restore_modules(source, manifest, modules_root=modules_root, force=force)
        return path
    if shutil.which("pg_restore") is None:
        raise RuntimeError("this is a PostgreSQL backup and pg_restore is not on PATH")
    with tempfile.NamedTemporaryFile(suffix=".dump", delete=False) as handle:
        handle.write(plain)
        dump = Path(handle.name)
    try:
        target = postgres_cli_url(url)
        _restore_postgres(target, dump)
    finally:
        dump.unlink(missing_ok=True)
    restore_modules(source, manifest, modules_root=modules_root, force=force)
    return Path(url)


def _passphrase(needed: bool) -> str | None:
    """The passphrase from the environment, or a prompt; never from an argument."""
    value = os.environ.get(PASSPHRASE_ENV, "").strip()
    if value:
        return value
    if not needed:
        return None
    if sys.stdin.isatty():
        typed = getpass.getpass("Backup passphrase: ").strip()
        if typed:
            return typed
    raise RuntimeError(
        f"no passphrase: set {PASSPHRASE_ENV}, or run this in a terminal so you can type one"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    make = sub.add_parser("backup", help="copy the database into a new folder")
    make.add_argument("--to", type=Path, default=None)
    make.add_argument("--database-url", default=None)
    make.add_argument(
        "--no-encrypt",
        action="store_true",
        help="write a plain copy on purpose; the default is to encrypt",
    )

    check = sub.add_parser("verify", help="check a backup's manifest and hashes")
    check.add_argument("--from", dest="source", type=Path, required=True)

    put = sub.add_parser("restore", help="put a backup back")
    put.add_argument("--from", dest="source", type=Path, required=True)
    put.add_argument("--database-url", default=None)
    put.add_argument("--force", action="store_true")
    put.add_argument("--modules-root", type=Path, default=None)

    options = parser.parse_args(argv)
    if options.command == "backup":
        encrypt = not options.no_encrypt
        folder = options.to or BACKUPS / f"skylar-{_stamp()}"
        manifest = backup(
            folder,
            database_url=options.database_url,
            passphrase=_passphrase(encrypt),
            encrypt=encrypt,
        )
        print(f"backup: {folder}")
        print(
            f"  {manifest['database']['kind']} {manifest['database']['file']}, "
            f"{manifest['database']['bytes']} bytes"
        )
        print(f"  sha256 {manifest['database']['sha256']}")
        if manifest["database"]["cipher"]:
            print(f"  encrypted with {CIPHER_NAME}")
        else:
            print("  WARNING: this copy is not encrypted")
        return 0
    if options.command == "verify":
        manifest = verify(options.source, _passphrase(False))
        print(f"verified: {options.source} ({manifest['database']['kind']})")
        return 0
    manifest = _manifest(options.source)
    passphrase = _passphrase(bool(manifest["database"].get("cipher")))
    target = restore(
        options.source,
        database_url=options.database_url,
        force=options.force,
        passphrase=passphrase,
        modules_root=options.modules_root,
    )
    print(f"restored: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
