"""Module token primitives and the protected central runtime token file.

The central database stores only SHA-256 hashes. The active plain token for a
module lives in one git-ignored runtime file under `SKYLAR_MODULE_TOKEN_DIR`
(mode 0600) so module adapters can use a rotated token without editing `.env`.
"""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import json
import os
import re
import secrets
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

__all__ = [
    "MODULE_ID_RE",
    "clear_runtime_token",
    "fingerprint_module_token",
    "hash_module_token",
    "new_module_token",
    "read_runtime_token",
    "sync_module_token_revocation",
    "sync_module_token_rotation",
    "verify_module_token",
    "write_runtime_token",
]

MODULE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")


def new_module_token(module_id: str) -> str:
    """Make one random module bearer token with a readable module prefix."""
    if not MODULE_ID_RE.match(module_id):
        raise ValueError("module id must be lowercase letters, digits, '_' or '-'")
    return f"skylar-module-{module_id}-{secrets.token_urlsafe(32)}"


def hash_module_token(token: str) -> str:
    """The SHA-256 hex digest stored in the central database."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_module_token(token: str, token_hash: str) -> bool:
    """Compare a presented token with a stored hash in constant time."""
    return hmac.compare_digest(hash_module_token(token), token_hash)


def fingerprint_module_token(token_hash: str) -> str:
    """A short, non-secret identifier for lists and audit summaries."""
    return token_hash[:12]


def _validate_module_id(module_id: str) -> None:
    if not MODULE_ID_RE.match(module_id):
        raise ValueError("module id must be lowercase letters, digits, '_' or '-'")


def runtime_token_path(token_dir: Path, module_id: str) -> Path:
    _validate_module_id(module_id)
    return token_dir / f"{module_id}.json"


def write_runtime_token(token_dir: Path, module_id: str, label: str, token: str) -> Path:
    """Write the active token for one module to a private runtime file."""
    path = runtime_token_path(token_dir, module_id)
    token_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "module": module_id,
        "label": label,
        "token": token,
        "updated_at": datetime.now(UTC).isoformat(),
    }
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    with contextlib.suppress(OSError):
        os.chmod(temporary, 0o600)
    temporary.replace(path)
    return path


def clear_runtime_token(token_dir: Path, module_id: str) -> Path:
    """Write an empty active token so adapters do not fall back to an old env token."""
    return write_runtime_token(token_dir, module_id, "", "")


def read_runtime_token(token_dir: Path, module_id: str) -> str | None:
    """Return the runtime token, None when no file exists, or '' when cleared.

    A malformed file returns '' instead of falling back to an old environment
    token; this fails closed after a damaged rotation file.
    """
    path = runtime_token_path(token_dir, module_id)
    if not path.is_file():
        return None
    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    if not isinstance(data, dict) or data.get("module") != module_id:
        return ""
    token = data.get("token")
    return token if isinstance(token, str) else ""


def _module_store_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _module_store_paths(data_dir: Path) -> tuple[Path, Path]:
    return data_dir / "tokens.json", data_dir / "token-audit.jsonl"


def _load_module_store_document(data_dir: Path) -> dict[str, Any]:
    path, _ = _module_store_paths(data_dir)
    if not path.is_file():
        return {}
    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dict(data) if isinstance(data, dict) else {}


def _module_store_entries(document: dict[str, Any]) -> list[dict[str, Any]]:
    tokens = document.get("tokens", [])
    if not isinstance(tokens, list):
        return []
    return [dict(item) for item in tokens if isinstance(item, dict)]


def _save_module_store(
    data_dir: Path, entries: list[dict[str, Any]], *, bootstrap_revoked: bool = False
) -> None:
    path, _ = _module_store_paths(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {"version": 1, "tokens": entries}
    if bootstrap_revoked:
        payload["bootstrap_revoked"] = True
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    temporary.replace(path)


def _append_module_store_audit(data_dir: Path, action: str, label: str, token_hash: str) -> None:
    _, audit_path = _module_store_paths(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    event = {
        "at": _module_store_now(),
        "action": action,
        "label": label,
        "fingerprint": fingerprint_module_token(token_hash),
    }
    with audit_path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, sort_keys=True) + "\n")


def sync_module_token_rotation(data_dir: Path, label: str, token_hash: str) -> Path:
    """Sync one rotated hash into a module's own tokens.json and audit file.

    The module stores only hashes and reloads the file on every call, so a
    central rotation is accepted without a restart. Older active labels become
    retiring and stay valid for the overlap window until central revokes them.
    An existing bootstrap revocation flag is kept, so a later rotation does not
    re-enable the environment bootstrap token.
    """
    document = _load_module_store_document(data_dir)
    bootstrap_revoked = document.get("bootstrap_revoked") is True
    entries = _module_store_entries(document)
    for item in entries:
        if item.get("label") != label and item.get("status", "active") == "active":
            item["status"] = "retiring"
    entries = [item for item in entries if item.get("label") != label]
    entries.append(
        {
            "label": label,
            "hash": token_hash,
            "fingerprint": fingerprint_module_token(token_hash),
            "status": "active",
            "created_at": _module_store_now(),
        }
    )
    _save_module_store(data_dir, entries, bootstrap_revoked=bootstrap_revoked)
    _append_module_store_audit(data_dir, "rotate", label, token_hash)
    return data_dir / "tokens.json"


def sync_module_token_revocation(data_dir: Path, label: str) -> bool:
    """Mark one label revoked and reject the bootstrap env hash in a module store.

    Returns False only when the label was already revoked and the bootstrap
    revocation flag was already set.
    """
    document = _load_module_store_document(data_dir)
    entries = _module_store_entries(document)
    changed = False
    for item in entries:
        if item.get("label") == label and item.get("status") != "revoked":
            item["status"] = "revoked"
            item["revoked_at"] = _module_store_now()
            changed = True
    bootstrap_changed = document.get("bootstrap_revoked") is not True
    if not changed and not bootstrap_changed:
        return False
    _save_module_store(data_dir, entries, bootstrap_revoked=True)
    if changed:
        token_hash = next(
            (str(item.get("hash", "")) for item in entries if item.get("label") == label),
            "",
        )
        if token_hash:
            _append_module_store_audit(data_dir, "revoke", label, token_hash)
    return True


def runtime_token_record(token_dir: Path, module_id: str) -> dict[str, Any] | None:
    path = runtime_token_path(token_dir, module_id)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None
