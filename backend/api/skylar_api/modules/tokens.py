"""Central module token rotation, revocation and audit path.

The database keeps only SHA-256 hashes. Rotation writes the new active plain
token to the protected runtime file so adapters pick it up without editing the
central `.env` token. Every action is appended to the central audit log and
never includes the plain token or the full hash.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from core.module_tokens import (
    MODULE_ID_RE,
    clear_runtime_token,
    fingerprint_module_token,
    hash_module_token,
    new_module_token,
    read_runtime_token,
    runtime_token_record,
    sync_module_token_revocation,
    sync_module_token_rotation,
    verify_module_token,
    write_runtime_token,
)
from skylar_api.db import Database
from skylar_api.models import ModuleTokenRow

__all__ = [
    "MODULE_ID_RE",
    "ModuleTokenService",
    "clear_runtime_token",
    "fingerprint_module_token",
    "hash_module_token",
    "new_module_token",
    "read_runtime_token",
    "verify_module_token",
    "write_runtime_token",
]

_ACTIONS = ("module.token.rotate", "module.token.revoke")


def _iso(value: datetime | None) -> str:
    return value.isoformat() if value else ""


def _public_row(row: ModuleTokenRow) -> dict[str, Any]:
    return {
        "id": row.id,
        "module_id": row.module_id,
        "label": row.label,
        "status": row.status,
        "fingerprint": fingerprint_module_token(row.token_hash),
        "created_at": _iso(row.created_at),
        "revoked_at": _iso(row.revoked_at),
    }


def _check_module_and_label(module_id: str, label: str) -> tuple[str, str]:
    clean_module = module_id.strip().lower()
    if not MODULE_ID_RE.match(clean_module):
        raise ValueError("module id must be lowercase letters, digits, '_' or '-'")
    clean_label = label.strip()
    if (
        not clean_label
        or len(clean_label) > 80
        or not all(char.isalnum() or char in "-_." for char in clean_label)
    ):
        raise ValueError("label must be 1 to 80 characters: letters, digits, '-', '_' or '.'")
    return clean_module, clean_label


class ModuleTokenService:
    def __init__(
        self,
        database: Database,
        token_dir: Path,
        module_data_dirs: Mapping[str, Path] | None = None,
    ) -> None:
        self.database = database
        self.token_dir = token_dir
        self.module_data_dirs = {
            module_id.strip().lower(): Path(data_dir)
            for module_id, data_dir in (module_data_dirs or {}).items()
        }

    async def rotate(
        self, module_id: str, label: str, *, actor: str = "operator"
    ) -> dict[str, Any]:
        module, clean_label = _check_module_and_label(module_id, label)
        token = new_module_token(module)
        token_hash = hash_module_token(token)
        try:
            row = await self.database.rotate_module_token(
                module_id=module, label=clean_label, token_hash=token_hash
            )
        except ValueError:
            raise
        write_runtime_token(self.token_dir, module, clean_label, token)
        data_dir = self.module_data_dirs.get(module)
        if data_dir is not None:
            sync_module_token_rotation(data_dir, clean_label, token_hash)
        await self.database.add_audit_event(
            tool="module.token.rotate",
            state="ok",
            inputs_summary=f"{module}:{clean_label}",
            decided_by=actor[:64],
        )
        public = _public_row(row)
        public["token_hash"] = row.token_hash
        return public

    async def revoke(
        self, module_id: str, label: str, *, actor: str = "operator"
    ) -> dict[str, Any]:
        module, clean_label = _check_module_and_label(module_id, label)
        row = await self.database.revoke_module_token(module_id=module, label=clean_label)
        if row is None:
            raise ValueError(f"unknown token label for {module}: {clean_label}")
        record = runtime_token_record(self.token_dir, module)
        if record is not None and record.get("label") == clean_label:
            clear_runtime_token(self.token_dir, module)
        data_dir = self.module_data_dirs.get(module)
        if data_dir is not None:
            sync_module_token_revocation(data_dir, clean_label)
        await self.database.add_audit_event(
            tool="module.token.revoke",
            state="ok",
            inputs_summary=f"{module}:{clean_label}",
            decided_by=actor[:64],
        )
        return _public_row(row)

    async def list_tokens(self, module_id: str | None = None) -> list[dict[str, Any]]:
        module = module_id.strip().lower() if module_id is not None else None
        if module is not None and not MODULE_ID_RE.match(module):
            raise ValueError("module id must be lowercase letters, digits, '_' or '-'")
        rows = await self.database.list_module_tokens(module)
        return [_public_row(row) for row in rows]

    async def audit(self, limit: int = 50) -> list[dict[str, Any]]:
        bounded = max(1, min(limit, 500))
        events = await self.database.audit_events(limit=5000)
        return [event for event in events if event.get("tool") in _ACTIONS][:bounded]
