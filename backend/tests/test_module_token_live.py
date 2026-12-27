"""Live loopback check: real modules accept central rotation and reject revoked tokens."""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import time
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.module_tokens import hash_module_token, read_runtime_token
from skylar_api.db import Database
from skylar_api.main import create_app
from skylar_api.modules.tokens import ModuleTokenService

BACKEND_ROOT = Path(__file__).resolve().parents[1]
MODULES_ROOT = BACKEND_ROOT.parent / "modules"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_ready(process: subprocess.Popen[str], base_url: str) -> None:
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        if process.poll() is not None:
            stderr = process.stderr.read() if process.stderr is not None else ""
            pytest.fail(f"module exited early: {stderr[-500:]}")
        try:
            if httpx.get(base_url + "/health", timeout=1.0).status_code == 200:
                return
        except httpx.HTTPError:
            time.sleep(0.2)
    pytest.fail("module did not become ready")


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("module_id", "repo_name", "command", "env_prefix", "route"),
    [
        (
            "m12",
            "skylar-module-software-engineering",
            "skylar-module-software-engineering",
            "MODULE_SOFTWARE_ENGINEERING_",
            "/api/modules/m12/health",
        ),
        (
            "llm",
            "skylar-module-llm",
            "skylar-module-llm",
            "MODULE_LLM_",
            "/api/modules/llm/health",
        ),
    ],
)
async def test_central_rotation_and_revocation_against_live_module(
    monkeypatch: pytest.MonkeyPatch,
    settings_factory: Any,
    tmp_path: Path,
    module_id: str,
    repo_name: str,
    command: str,
    env_prefix: str,
    route: str,
) -> None:
    module_root = MODULES_ROOT / repo_name
    if not (module_root / "pyproject.toml").is_file():
        pytest.skip(f"{module_id} module checkout is not present")
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")

    legacy_token = secrets.token_urlsafe(24)
    module_data_dir = tmp_path / f"{module_id}-module-data"
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    env = {
        **os.environ,
        f"{env_prefix}TOKEN_HASH": hashlib.sha256(legacy_token.encode("utf-8")).hexdigest(),
        f"{env_prefix}PORT": str(port),
        f"{env_prefix}DATA_DIR": str(module_data_dir),
    }
    if module_id == "llm":
        env.update({"MODULE_LLM_PROVIDER": "fake", "MODULE_LLM_MODEL": "fake-1"})

    process = subprocess.Popen(
        [uv, "run", command],
        cwd=module_root,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        _wait_ready(process, base_url)
        assert (
            httpx.get(base_url + "/capabilities", headers=_bearer(legacy_token)).status_code == 200
        )

        overrides: dict[str, object] = {
            "network_allowed": True,
            "m12_data_dir": str(module_data_dir if module_id == "m12" else tmp_path / "m12-unused"),
            "llm_data_dir": str(module_data_dir if module_id == "llm" else tmp_path / "llm-unused"),
        }
        if module_id == "m12":
            overrides.update(
                {
                    "use_module_m12": True,
                    "m12_base_url": base_url,
                    "m12_token": legacy_token,
                }
            )
        else:
            overrides.update(
                {
                    "use_module_llm": True,
                    "llm_base_url": base_url,
                    "llm_token": legacy_token,
                }
            )
        settings = settings_factory(**overrides)
        await prepare_database(settings.db_url)
        database = Database(settings.db_url)
        service = ModuleTokenService(database, settings.module_token_dir, settings.module_data_dirs)
        try:
            client = TestClient(create_app(settings), headers=AUTH)
            before = client.get(route)
            assert before.status_code == 200
            assert before.json().get("enabled") is True

            await service.rotate(module_id, "live-1")
            token1 = read_runtime_token(settings.module_token_dir, module_id)
            assert token1 and token1 != legacy_token
            assert httpx.get(base_url + "/capabilities", headers=_bearer(token1)).status_code == 200
            assert (
                httpx.get(base_url + "/capabilities", headers=_bearer(legacy_token)).status_code
                == 200
            )
            after_first = client.get(route)
            assert after_first.status_code == 200
            assert after_first.json()["health"]["service"] == repo_name

            await service.rotate(module_id, "live-2")
            token2 = read_runtime_token(settings.module_token_dir, module_id)
            assert token2 and token2 not in {legacy_token, token1}
            assert httpx.get(base_url + "/capabilities", headers=_bearer(token2)).status_code == 200
            assert httpx.get(base_url + "/capabilities", headers=_bearer(token1)).status_code == 200
            after_second = client.get(route)
            assert after_second.status_code == 200
            assert after_second.json()["health"]["service"] == repo_name

            await service.revoke(module_id, "live-1")
            assert httpx.get(base_url + "/capabilities", headers=_bearer(token1)).status_code == 401
            assert httpx.get(base_url + "/capabilities", headers=_bearer(token2)).status_code == 200
            assert (
                httpx.get(base_url + "/capabilities", headers=_bearer(legacy_token)).status_code
                == 401
            )
            after_first_revoke = client.get(route)
            assert after_first_revoke.status_code == 200
            assert after_first_revoke.json()["health"]["service"] == repo_name

            await service.revoke(module_id, "live-2")
            assert httpx.get(base_url + "/capabilities", headers=_bearer(token2)).status_code == 401
            assert (
                httpx.get(base_url + "/capabilities", headers=_bearer(legacy_token)).status_code
                == 401
            )
            assert read_runtime_token(settings.module_token_dir, module_id) == ""
            after_second_revoke = client.get(route)
            assert after_second_revoke.status_code == 200
            assert after_second_revoke.json()["capabilities"] == []

            store_text = (module_data_dir / "tokens.json").read_text(encoding="utf-8")
            store = json.loads(store_text)
            assert store.get("bootstrap_revoked") is True
            assert {row["label"]: row["status"] for row in store["tokens"]} == {
                "live-1": "revoked",
                "live-2": "revoked",
            }
            assert {row["hash"] for row in store["tokens"]} == {
                hash_module_token(token1),
                hash_module_token(token2),
            }
            assert token1 not in store_text
            assert token2 not in store_text
            assert legacy_token not in store_text

            audit_text = (module_data_dir / "token-audit.jsonl").read_text(encoding="utf-8")
            actions = [json.loads(line)["action"] for line in audit_text.splitlines()]
            assert actions == ["rotate", "rotate", "revoke", "revoke"]
            for secret in (
                token1,
                token2,
                legacy_token,
                hash_module_token(token1),
                hash_module_token(token2),
            ):
                assert secret not in audit_text
        finally:
            await database.dispose()
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def test_settings_read_module_data_dirs_from_environment(tmp_path: Path) -> None:
    m12_data = tmp_path / "m12"
    llm_data = tmp_path / "llm"
    settings = Settings.from_env(
        {
            "SKYLAR_MODULE_M12_DATA_DIR": str(m12_data),
            "MODULE_LLM_DATA_DIR": str(llm_data),
            "SKYLAR_ACCESS_TOKEN": "test-token-0123456789abcdef0123",
        }
    )
    assert settings.module_data_dirs == {"m12": m12_data, "llm": llm_data}
