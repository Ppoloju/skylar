"""Tests for fallback routing, graceful degradation, metrics and error types."""

from __future__ import annotations

import asyncio

import pytest
from support import FakeClient, FakeResponse, module_record, module_registry

from skylar_api.modules.router import ModuleRouter, ModuleUnavailableError


def test_fallback_routes_to_second_provider() -> None:
    reg = module_registry(
        module_record("m1", "http://127.0.0.1:8810"),
        module_record("m2", "http://127.0.0.1:8811"),
    )
    client = FakeClient(
        {
            "http://127.0.0.1:8810/capabilities": FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8811/capabilities": FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8810/v1/execute": FakeResponse(503, {"detail": "down"}),
            "http://127.0.0.1:8811/v1/execute": FakeResponse(200, {"status": "ok"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    result = asyncio.run(router.execute("m1", "x.read", {}))
    assert result.get("status") == "ok"


def test_graceful_degradation_returns_envelope() -> None:
    reg = module_registry(module_record("m1", "http://127.0.0.1:8812"))
    client = FakeClient(
        {
            "http://127.0.0.1:8812/capabilities": FakeResponse(200, {"capabilities": []}),
            "http://127.0.0.1:8812/v1/execute": FakeResponse(503, {"detail": "down"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    result = asyncio.run(router.execute("m1", "x.read", {}, allow_degraded=True))
    assert result.get("status") == "degraded"


def test_module_unavailable_error_type() -> None:
    reg = module_registry(module_record("m1", "http://127.0.0.1:8813"))
    client = FakeClient(
        {
            "http://127.0.0.1:8813/capabilities": FakeResponse(200, {"capabilities": []}),
            "http://127.0.0.1:8813/v1/execute": FakeResponse(503, {"detail": "down"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    with pytest.raises(ModuleUnavailableError):
        asyncio.run(router.execute("m1", "x.read", {}))


def test_metrics_recorded() -> None:
    reg = module_registry(module_record("m1", "http://127.0.0.1:8814"))
    client = FakeClient(
        {
            "http://127.0.0.1:8814/capabilities": FakeResponse(200, {"capabilities": []}),
            "http://127.0.0.1:8814/v1/execute": FakeResponse(200, {"status": "ok"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    asyncio.run(router.execute("m1", "x.read", {}))
    m = router.metrics()
    assert "m1" in m
    assert m["m1"]["calls"] >= 1


def test_retry_retries_then_succeeds(monkeypatch: pytest.MonkeyPatch) -> None:
    reg = module_registry(module_record("m", "http://127.0.0.1:8820", max_retries=1))
    slept: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        slept.append(seconds)

    monkeypatch.setattr("skylar_api.modules.router.asyncio.sleep", fake_sleep)

    class _RetryClient:
        def __init__(self) -> None:
            self.calls: list[str] = []
            self._n = 0

        async def get(self, url, **kwargs):
            self.calls.append(url)
            return FakeResponse(200, {"capabilities": []})

        async def post(self, url, **kwargs):
            self.calls.append(url)
            self._n += 1
            if self._n == 1:
                return FakeResponse(500, {"error": "boom"})
            return FakeResponse(200, {"status": "ok"})

        async def aclose(self):
            return None

    client = _RetryClient()
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    result = asyncio.run(router.execute("m", "x.read", {}))
    assert result.get("status") == "ok"
    assert len([c for c in client.calls if "execute" in c]) == 2
    assert slept == [0.2]


def test_idempotency_persistence_roundtrip(tmp_path) -> None:
    from skylar_api.modules.idempotency import IdempotencyStore

    path = tmp_path / "idem.json"
    store = IdempotencyStore(path=path)
    store.put("k", {"a": 1}, {"status": "ok"})
    store2 = IdempotencyStore(path=path)
    entry = store2.get("k")
    assert entry is not None
    assert entry.response == {"status": "ok"}
    assert store2.conflict("k", {"a": 1}) is False
    assert store2.conflict("k", {"a": 2}) is True


def test_router_audit_sink_called() -> None:
    reg = module_registry(module_record("m", "http://127.0.0.1:8821"))
    client = FakeClient({"http://127.0.0.1:8821/v1/execute": FakeResponse(200, {"status": "ok"})})
    seen: list[tuple] = []

    def audit(module_id, capability, state):
        seen.append((module_id, capability, state))

    router = ModuleRouter(reg, client=client, token="tok", audit=audit)
    asyncio.run(router.execute("m", "x.read", {}))
    assert ("m", "x.read", "ok") in seen


def test_health_lifecycle_emit() -> None:
    from skylar_api.modules.health import HealthPoller

    reg = module_registry(module_record("m", "http://127.0.0.1:8822"))
    client = FakeClient({"http://127.0.0.1:8822/health": FakeResponse(200, {"status": "ok"})})
    seen: list[tuple] = []

    async def audit(tool, state):
        seen.append((tool, state))

    poller = HealthPoller(reg, client=client, lifecycle_audit=audit)
    asyncio.run(poller.poll_once())
    assert any(t[0] == "module.m.health" for t in seen)


def test_scheduler_dependency_ordering(monkeypatch, tmp_path) -> None:
    import yaml

    from core.module_tokens import hash_module_token

    token = "skylar-module-dep-token-0123456789abcdef01234567"
    token_hash = hash_module_token(token)
    path = tmp_path / "modules.yaml"
    data = {
        "version": 1,
        "modules": [
            {
                "id": "child",
                "repo": "r",
                "version": "0.1.0",
                "contract": ">=1.0 <2.0",
                "enabled": True,
                "transport": "http",
                "base_url": "http://127.0.0.1:8801",
                "depends_on": ["parent"],
                "start": {
                    "command": ["uv", "run", "x"],
                    "working_dir": "${SKYLAR_HOME}/modules/child",
                    "on_demand": True,
                    "idle_stop_s": 600,
                },
                "auth": {
                    "token_env": "SKYLAR_MODULE_CHILD_TOKEN",
                    "token_hash": token_hash,
                    "scopes": ["example.read"],
                },
            },
            {
                "id": "parent",
                "repo": "r",
                "version": "0.1.0",
                "contract": ">=1.0 <2.0",
                "enabled": True,
                "transport": "http",
                "base_url": "http://127.0.0.1:8801",
                "start": {
                    "command": ["uv", "run", "x"],
                    "working_dir": "${SKYLAR_HOME}/modules/parent",
                    "on_demand": True,
                    "idle_stop_s": 600,
                },
                "auth": {
                    "token_env": "SKYLAR_MODULE_PARENT_TOKEN",
                    "token_hash": token_hash,
                    "scopes": ["example.read"],
                },
            },
        ],
    }
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    from skylar_api.modules.registry import load_registry
    from skylar_api.modules.scheduler import ModuleScheduler

    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    started: list[str] = []

    class _FakeProcess:
        def poll(self):
            return None

        def terminate(self):
            pass

        def wait(self, timeout=None):
            return 0

        def kill(self):
            pass

    def fake_start(record, *, token_dir):
        started.append(record.id)
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    returned = scheduler.start_all()
    assert returned == ["parent", "child"]
    assert started == ["parent", "child"]


def test_hot_reload_endpoint(settings_factory, tmp_path, monkeypatch) -> None:
    import pathlib

    from support import AUTH, prepare_database

    path = pathlib.Path(tmp_path) / "modules.yaml"
    path.write_text("version: 1\nmodules: []\n", encoding="utf-8")
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    from fastapi.testclient import TestClient

    from skylar_api.main import create_app

    app = create_app(settings)
    client = TestClient(app, headers=AUTH)
    response = client.post("/api/modules/reload")
    assert response.status_code == 200
    assert response.json()["modules"] == []


def test_per_module_timeout_passed_to_client() -> None:
    reg = module_registry(module_record("m", "http://127.0.0.1:8823", timeout_s=7.5, max_retries=0))

    class _CapturingClient:
        def __init__(self) -> None:
            self.timeouts: list = []
            self.calls: list[str] = []

        async def get(self, url, **kwargs):
            self.calls.append(url)
            return FakeResponse(200, {"capabilities": []})

        async def post(self, url, **kwargs):
            self.calls.append(url)
            self.timeouts.append(kwargs.get("timeout"))
            return FakeResponse(200, {"status": "ok"})

        async def aclose(self):
            return None

    client = _CapturingClient()
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    asyncio.run(router.execute("m", "x.read", {}))
    assert client.timeouts and client.timeouts[0] == 7.5


def test_fallback_exhaustion_raises() -> None:
    reg = module_registry(
        module_record("m1", "http://127.0.0.1:8824"),
        module_record("m2", "http://127.0.0.1:8825"),
    )
    client = FakeClient(
        {
            "http://127.0.0.1:8824/capabilities": FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8825/capabilities": FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8824/v1/execute": FakeResponse(503, {"detail": "down"}),
            "http://127.0.0.1:8825/v1/execute": FakeResponse(503, {"detail": "down"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    with pytest.raises(ModuleUnavailableError):
        asyncio.run(router.execute("m1", "x.read", {}))
