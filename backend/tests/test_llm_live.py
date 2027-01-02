"""Live loopback check: central LLM status route calls the real E03 module."""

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

import httpx
import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from skylar_api.main import create_app

MODULE_ROOT = Path(__file__).resolve().parents[2] / "modules" / "skylar-module-llm"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.asyncio
async def test_llm_health_route_against_live_module(
    monkeypatch: pytest.MonkeyPatch, settings_factory, tmp_path: Path
) -> None:
    if not (MODULE_ROOT / "pyproject.toml").is_file():
        pytest.skip("LLM module checkout is not present")
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")
    token = secrets.token_urlsafe(24)
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    port = _free_port()
    env = {
        **os.environ,
        "MODULE_LLM_TOKEN_HASH": digest,
        "MODULE_LLM_PORT": str(port),
        "MODULE_LLM_DATA_DIR": str(tmp_path / "llm-data"),
        "MODULE_LLM_PROVIDER": "fake",
        "MODULE_LLM_MODEL": "fake-1",
    }
    process = subprocess.Popen(
        [uv, "run", "skylar-module-llm"],
        cwd=MODULE_ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 40
        ready = False
        while time.monotonic() < deadline:
            if process.poll() is not None:
                stderr = process.stderr.read() if process.stderr is not None else ""
                pytest.fail(f"LLM module exited early: {stderr[-500:]}")
            try:
                if httpx.get(base_url + "/health", timeout=1.0).status_code == 200:
                    ready = True
                    break
            except httpx.HTTPError:
                time.sleep(0.2)
        assert ready, "LLM module did not become ready"

        settings = settings_factory(
            network_allowed=True,
            use_module_llm=True,
            llm_base_url=base_url,
            llm_token=token,
        )
        await prepare_database(settings.db_url)
        client = TestClient(create_app(settings), headers=AUTH)
        response = client.get("/api/modules/llm/health")
        assert response.status_code == 200
        body = response.json()
        assert body["enabled"] is True
        assert body["compatible"] is True
        assert body["health"]["service"] == "skylar-module-llm"
        assert "llm.complete" in body["capabilities"]

        # Central chat now streams through the real E03 module.
        with client.stream("POST", "/api/chat", json={"message": "hello"}) as stream:
            assert stream.status_code == 200
            chat_body = "".join(stream.iter_text())
        chat_events = [
            json.loads(line[6:]) for line in chat_body.splitlines() if line.startswith("data: ")
        ]
        reply = "".join(str(event["delta"]) for event in chat_events if event.get("delta"))
        assert reply
        assert any(event.get("done") for event in chat_events)
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
