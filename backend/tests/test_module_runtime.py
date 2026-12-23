"""App startup wiring for the configured module registry."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest
import yaml
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.errors import ConfigError
from core.module_tokens import hash_module_token
from skylar_api.main import create_app
from skylar_api.modules.process import ModuleProcessError

TOKEN = "skylar-module-runtime-token-0123456789abcdef01234567"
TOKEN_HASH = hash_module_token(TOKEN)


def _module(module_id: str, *, enabled: bool) -> dict[str, Any]:
    return {
        "id": module_id,
        "repo": f"skylar-module-{module_id}",
        "version": "0.1.0",
        "contract": ">=1.0 <2.0",
        "enabled": enabled,
        "transport": "http",
        "base_url": "http://127.0.0.1:8801",
        "start": {
            "command": ["uv", "run", f"skylar-module-{module_id}"],
            "working_dir": f"${{SKYLAR_HOME}}/modules/{module_id}",
        },
        "auth": {
            "token_env": f"SKYLAR_MODULE_{module_id.upper()}_TOKEN",
            "token_hash": TOKEN_HASH,
            "scopes": ["example.read"],
        },
    }


def _registry(path: Path, modules: list[dict[str, Any]]) -> Path:
    data = {"version": 1, "modules": modules}
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


class _FakeProcess:
    pid = 4321

    def __init__(self) -> None:
        self.terminated = False
        self.killed = False

    def poll(self) -> int | None:
        return 0 if self.terminated or self.killed else None

    def terminate(self) -> None:
        self.terminated = True

    def kill(self) -> None:
        self.killed = True

    def wait(self, timeout: float | None = None) -> int:
        del timeout
        return 0


def test_app_startup_loads_registry_starts_enabled_modules_and_stops_them(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    nostart = _module("nostart", enabled=True)
    del nostart["start"]
    path = _registry(
        tmp_path / "modules.yaml",
        [_module("example", enabled=True), _module("disabled", enabled=False), nostart],
    )
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    started: list[str] = []
    process = _FakeProcess()

    def fake_start(record: Any, *, token_dir: Path) -> _FakeProcess:
        del token_dir
        started.append(record.id)
        return process

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings)
    assert app.state.module_registry.get("example") is not None
    assert app.state.module_registry.get("disabled") is not None
    assert app.state.module_registry.get("nostart") is not None
    with TestClient(app, headers=AUTH) as client:
        assert client.get("/health").status_code == 200
        assert started == ["example"]
        assert set(app.state.module_processes.processes) == {"example"}
        assert app.state.module_processes.processes["example"] is process
    assert process.terminated is True
    assert app.state.module_processes.processes == {}


def test_app_startup_rejects_bad_registry_and_survives_a_failed_module_start(
    settings_factory: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bad = _registry(tmp_path / "bad.yaml", [_module("example", enabled=True)])
    loaded = yaml.safe_load(bad.read_text(encoding="utf-8"))
    loaded["modules"][0]["auth"]["token"] = TOKEN
    bad.write_text(yaml.safe_dump(loaded, sort_keys=False), encoding="utf-8")
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", bad)
    with pytest.raises(ConfigError, match="invalid module registry") as caught:
        create_app(settings_factory())
    assert TOKEN not in str(caught.value)
    assert TOKEN_HASH not in str(caught.value)

    path = _registry(
        tmp_path / "modules.yaml",
        [_module("broken", enabled=True), _module("working", enabled=True)],
    )
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    started: list[str] = []

    def start_or_fail(record: Any, *, token_dir: Path) -> _FakeProcess:
        del token_dir
        if record.id == "broken":
            raise ModuleProcessError("module broken token is cleared or revoked")
        started.append(record.id)
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", start_or_fail)
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings)
    with TestClient(app, headers=AUTH) as client:
        assert client.get("/health").status_code == 200
        assert started == ["working"]
        assert set(app.state.module_processes.processes) == {"working"}
