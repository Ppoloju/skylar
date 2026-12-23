"""Central module token rotation, revocation, hashing and audit tests."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from support import AUTH, prepare_database

from core.config import Settings, default_database_url
from core.module_tokens import (
    fingerprint_module_token,
    hash_module_token,
    new_module_token,
    read_runtime_token,
    verify_module_token,
)
from research.devpilot_adapter import M12Adapter
from research.llm_adapter import LLMAdapter
from skylar_api.db import Database
from skylar_api.main import create_app
from skylar_api.models import ModuleTokenRow
from skylar_api.modules.tokens import ModuleTokenService

ROOT = Path(__file__).resolve().parents[1]


def test_module_token_primitives_hash_and_verify() -> None:
    token = new_module_token("m12")
    assert token.startswith("skylar-module-m12-")
    digest = hash_module_token(token)
    assert digest == hashlib.sha256(token.encode("utf-8")).hexdigest()
    assert len(digest) == 64
    assert verify_module_token(token, digest) is True
    assert verify_module_token(token + "x", digest) is False
    assert fingerprint_module_token(digest) == digest[:12]


@pytest.mark.asyncio
async def test_rotation_and_revocation_update_runtime_token_and_audit(
    settings_factory: Any,
) -> None:
    settings = settings_factory(
        use_module_m12=True,
        network_allowed=True,
        m12_token="legacy-env-token-value",
    )
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    service = ModuleTokenService(database, settings.module_token_dir)
    try:
        assert M12Adapter(settings=settings).token == "legacy-env-token-value"

        first = await service.rotate("m12", "2026-12")
        first_token = read_runtime_token(settings.module_token_dir, "m12")
        assert first_token
        assert first_token.startswith("skylar-module-m12-")
        assert first["token_hash"] == hash_module_token(first_token)
        assert first_token not in json.dumps(first)
        assert M12Adapter(settings=settings).token == first_token

        second = await service.rotate("m12", "2027-01")
        second_token = read_runtime_token(settings.module_token_dir, "m12")
        assert second_token and second_token != first_token
        assert M12Adapter(settings=settings).token == second_token

        rows = await service.list_tokens("m12")
        assert {(row["label"], row["status"]) for row in rows} == {
            ("2026-12", "retiring"),
            ("2027-01", "active"),
        }
        assert all("token_hash" not in row for row in rows)
        assert first_token not in json.dumps(rows)
        assert second_token not in json.dumps(rows)

        await service.revoke("m12", "2026-12")
        assert read_runtime_token(settings.module_token_dir, "m12") == second_token
        await service.revoke("m12", "2027-01")
        assert read_runtime_token(settings.module_token_dir, "m12") == ""
        assert M12Adapter(settings=settings).token == ""

        async with database.sessions() as session:
            stored = list((await session.scalars(select(ModuleTokenRow))).all())
        assert len(stored) == 2
        assert {row.status for row in stored} == {"revoked"}
        assert {row.token_hash for row in stored} == {
            hash_module_token(first_token),
            hash_module_token(second_token),
        }
        for row in stored:
            assert len(row.token_hash) == 64
            assert row.token_hash not in {first_token, second_token}

        events = await service.audit()
        assert [event["tool"] for event in events] == [
            "module.token.revoke",
            "module.token.revoke",
            "module.token.rotate",
            "module.token.rotate",
        ]
        dumped = json.dumps(events)
        assert first_token not in dumped
        assert second_token not in dumped
        assert first["token_hash"] not in dumped
        assert second["token_hash"] not in dumped
    finally:
        await database.dispose()


@pytest.mark.asyncio
async def test_llm_adapter_uses_rotated_runtime_token(settings_factory: Any) -> None:
    settings = settings_factory(network_allowed=True)
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    service = ModuleTokenService(database, settings.module_token_dir)
    try:
        result = await service.rotate("llm", "llm-2026-12")
        token = read_runtime_token(settings.module_token_dir, "llm")
        assert token and result["token_hash"] == hash_module_token(token)
        adapter = LLMAdapter(settings=settings, enabled=True)
        assert adapter.token == token
        await service.revoke("llm", "llm-2026-12")
        assert LLMAdapter(settings=settings, enabled=True).token == ""
    finally:
        await database.dispose()


@pytest.mark.asyncio
async def test_rotation_syncs_hash_only_store_for_m12_and_llm(settings_factory: Any) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    service = ModuleTokenService(database, settings.module_token_dir, settings.module_data_dirs)
    try:
        for module_id in ("m12", "llm"):
            data_dir = settings.module_data_dirs[module_id]
            await service.rotate(module_id, "sync-1")
            first = read_runtime_token(settings.module_token_dir, module_id)
            assert first
            store = json.loads((data_dir / "tokens.json").read_text(encoding="utf-8"))
            assert store["tokens"][0]["label"] == "sync-1"
            assert store["tokens"][0]["hash"] == hash_module_token(first)
            assert store["tokens"][0]["status"] == "active"
            assert first not in json.dumps(store)

            await service.rotate(module_id, "sync-2")
            second = read_runtime_token(settings.module_token_dir, module_id)
            assert second and second != first
            rows = json.loads((data_dir / "tokens.json").read_text(encoding="utf-8"))["tokens"]
            assert {(row["label"], row["status"]) for row in rows} == {
                ("sync-1", "retiring"),
                ("sync-2", "active"),
            }
            assert first not in json.dumps(rows)
            assert second not in json.dumps(rows)

            await service.revoke(module_id, "sync-1")
            rows = json.loads((data_dir / "tokens.json").read_text(encoding="utf-8"))["tokens"]
            assert {(row["label"], row["status"]) for row in rows} == {
                ("sync-1", "revoked"),
                ("sync-2", "active"),
            }
            await service.revoke(module_id, "sync-2")
            rows = json.loads((data_dir / "tokens.json").read_text(encoding="utf-8"))["tokens"]
            assert {row["status"] for row in rows} == {"revoked"}

            audit_text = (data_dir / "token-audit.jsonl").read_text(encoding="utf-8")
            assert '"action": "rotate"' in audit_text
            assert '"action": "revoke"' in audit_text
            assert first not in audit_text
            assert second not in audit_text
            assert hash_module_token(first) not in audit_text
            assert hash_module_token(second) not in audit_text
    finally:
        await database.dispose()


@pytest.mark.asyncio
async def test_rotation_rejects_duplicate_or_bad_labels(settings_factory: Any) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    service = ModuleTokenService(database, settings.module_token_dir)
    try:
        await service.rotate("m12", "dup")
        with pytest.raises(ValueError, match="already exists"):
            await service.rotate("m12", "dup")
        with pytest.raises(ValueError, match="module id"):
            await service.rotate("Bad Module", "label")
        with pytest.raises(ValueError, match="label"):
            await service.rotate("m12", "bad label!")
        with pytest.raises(ValueError, match="unknown token label"):
            await service.revoke("m12", "missing")
    finally:
        await database.dispose()


@pytest.mark.asyncio
async def test_token_rotation_is_visible_in_central_audit_route(settings_factory: Any) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    service = ModuleTokenService(database, settings.module_token_dir)
    try:
        result = await service.rotate("m12", "audit-route")
        token = read_runtime_token(settings.module_token_dir, "m12")
        assert token
    finally:
        await database.dispose()
    client = TestClient(create_app(settings), headers=AUTH)
    response = client.get("/api/audit?limit=10")
    assert response.status_code == 200
    body = response.json()
    assert any(item["tool"] == "module.token.rotate" for item in body["events"])
    dumped = json.dumps(body)
    assert token not in dumped
    assert result["token_hash"] not in dumped


def test_module_tokens_cli_rotates_lists_revokes_and_audits(tmp_path: Path) -> None:
    db_path = tmp_path / "cli.db"
    token_dir = tmp_path / "tokens"
    url = default_database_url(db_path)
    asyncio.run(prepare_database(url))
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"DATABASE_URL", "SKYLAR_MODULE_M12_TOKEN", "SKYLAR_MODULE_TOKEN_DIR"}
    }
    env["SKYLAR_DATABASE"] = str(db_path)
    env["SKYLAR_MODULE_TOKEN_DIR"] = str(token_dir)
    env["SKYLAR_MODULE_M12_DATA_DIR"] = str(tmp_path / "m12-data")
    env["SKYLAR_MODULE_LLM_DATA_DIR"] = str(tmp_path / "llm-data")

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "module_tokens.py"), *args],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    rotated = run("rotate", "--module", "m12", "--label", "cli-1")
    assert rotated.returncode == 0, rotated.stderr
    token = read_runtime_token(token_dir, "m12")
    assert token and token not in rotated.stdout
    assert hash_module_token(token) in rotated.stdout

    module_store = tmp_path / "m12-data" / "tokens.json"
    assert module_store.is_file()
    stored_store = json.loads(module_store.read_text(encoding="utf-8"))
    assert stored_store["tokens"][0]["hash"] == hash_module_token(token)
    assert stored_store["tokens"][0]["status"] == "active"
    assert token not in module_store.read_text(encoding="utf-8")

    listing = run("list", "--module", "m12")
    assert listing.returncode == 0
    assert "cli-1" in listing.stdout
    assert "active" in listing.stdout
    assert token not in listing.stdout

    audit = run("audit", "--limit", "10")
    assert audit.returncode == 0
    assert "module.token.rotate" in audit.stdout
    assert token not in audit.stdout

    revoked = run("revoke", "--module", "m12", "--label", "cli-1")
    assert revoked.returncode == 0
    assert read_runtime_token(token_dir, "m12") == ""
    assert token not in revoked.stdout
    revoked_store = json.loads(module_store.read_text(encoding="utf-8"))
    assert revoked_store["tokens"][0]["status"] == "revoked"
    assert token not in module_store.read_text(encoding="utf-8")
    module_audit = (tmp_path / "m12-data" / "token-audit.jsonl").read_text(encoding="utf-8")
    assert '"action": "rotate"' in module_audit
    assert '"action": "revoke"' in module_audit
    assert token not in module_audit
    assert hash_module_token(token) not in module_audit
    assert run("revoke", "--module", "m12", "--label", "missing").returncode == 1


def test_settings_reads_module_token_dir_environment(tmp_path: Path) -> None:
    token_dir = tmp_path / "custom-tokens"
    settings = Settings.from_env(
        {
            "SKYLAR_MODULE_TOKEN_DIR": str(token_dir),
            "SKYLAR_ACCESS_TOKEN": "test-token-0123456789abcdef0123",
        }
    )
    assert settings.module_token_dir == token_dir
