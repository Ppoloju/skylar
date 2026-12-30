"""Tests for the on-demand module scheduler."""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Any

import pytest
import yaml

from core.module_tokens import hash_module_token
from skylar_api.modules.registry import load_registry
from skylar_api.modules.scheduler import ModuleScheduler

TOKEN = "skylar-module-sched-token-0123456789abcdef01234567"
TOKEN_HASH = hash_module_token(TOKEN)


def _module(module_id: str, *, on_demand: bool = True, idle_stop_s: int = 1) -> dict[str, Any]:
    return {
        "id": module_id,
        "repo": f"skylar-module-{module_id}",
        "version": "0.1.0",
        "contract": ">=1.0 <2.0",
        "enabled": True,
        "transport": "http",
        "base_url": "http://127.0.0.1:8801",
        "start": {
            "command": ["uv", "run", f"skylar-module-{module_id}"],
            "working_dir": f"${{SKYLAR_HOME}}/modules/{module_id}",
            "on_demand": on_demand,
            "idle_stop_s": idle_stop_s,
        },
        "auth": {
            "token_env": f"SKYLAR_MODULE_{module_id.upper()}_TOKEN",
            "token_hash": TOKEN_HASH,
            "scopes": ["example.read"],
        },
    }


def _registry(path: Path, modules: list[dict[str, Any]]) -> Path:
    path.write_text(
        yaml.safe_dump({"version": 1, "modules": modules}, sort_keys=False), encoding="utf-8"
    )
    return path


class _FakeProcess:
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


def test_scheduler_start_all_and_stop(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    path = _registry(tmp_path / "modules.yaml", [_module("m1", on_demand=True)])
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    started: list[str] = []

    def fake_start(record: Any, *, token_dir: Any) -> _FakeProcess:
        del token_dir
        started.append(record.id)
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    out = scheduler.start_all()
    assert out == ["m1"]
    assert scheduler.is_running("m1") is True
    scheduler.stop_all()
    assert scheduler.is_running("m1") is False


def test_scheduler_ensure_started_on_demand(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path = _registry(tmp_path / "modules.yaml", [_module("m2", on_demand=True)])
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    started: list[str] = []

    def fake_start(record: Any, *, token_dir: Any) -> _FakeProcess:
        del token_dir
        started.append(record.id)
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    # not started yet
    assert scheduler.is_running("m2") is False
    ok = asyncio.run(scheduler.ensure_started("m2"))
    assert ok is True
    assert scheduler.is_running("m2") is True
    assert started == ["m2"]


def test_scheduler_concurrent_ensure_started_starts_once(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path = _registry(tmp_path / "modules.yaml", [_module("m6", on_demand=True)])
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    started: list[str] = []

    def fake_start(record: Any, *, token_dir: Any) -> _FakeProcess:
        del token_dir
        started.append(record.id)
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    results = asyncio.run(_ensure_twice(scheduler, "m6"))
    assert results == [True, True]
    assert started == ["m6"]
    assert scheduler.is_running("m6") is True


async def _ensure_twice(scheduler: ModuleScheduler, module_id: str) -> list[bool]:
    lock = scheduler._module_lock(module_id)
    await lock.acquire()
    tasks = [asyncio.create_task(scheduler.ensure_started(module_id)) for _ in range(2)]
    await asyncio.sleep(0)
    lock.release()
    return list(await asyncio.gather(*tasks))


def test_scheduler_stop_idle(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    path = _registry(tmp_path / "modules.yaml", [_module("m3", idle_stop_s=1)])
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))

    def fake_start(record: Any, *, token_dir: Any) -> _FakeProcess:
        del token_dir, record
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    scheduler.start_all()
    assert scheduler.is_running("m3") is True
    # age last_used
    scheduler.last_used["m3"] = time.monotonic() - 10
    stopped = scheduler.stop_idle()
    assert "m3" in stopped
    assert scheduler.is_running("m3") is False


def test_scheduler_touch_updates_last_used(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    path = _registry(tmp_path / "modules.yaml", [_module("m4", idle_stop_s=100)])
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))

    def fake_start(record: Any, *, token_dir: Any) -> _FakeProcess:
        del token_dir, record
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    scheduler.start_all()
    old = scheduler.last_used["m4"]
    time.sleep(0.05)
    scheduler.touch("m4")
    assert scheduler.last_used["m4"] > old


def test_scheduler_run_loop_stops_idle(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    path = _registry(tmp_path / "modules.yaml", [_module("m5", idle_stop_s=1)])
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))

    def fake_start(record: Any, *, token_dir: Any) -> _FakeProcess:
        del token_dir, record
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=0.01)
    scheduler.start_all()
    scheduler.last_used["m5"] = time.monotonic() - 10
    asyncio.run(_run_until_stopped(scheduler, "m5"))
    assert scheduler.is_running("m5") is False


async def _run_until_stopped(scheduler: ModuleScheduler, module_id: str) -> None:
    scheduler.start()
    loop = asyncio.get_running_loop()
    deadline = loop.time() + 2.0
    while scheduler.is_running(module_id) and loop.time() < deadline:
        await asyncio.sleep(0.01)
    await scheduler.stop()
