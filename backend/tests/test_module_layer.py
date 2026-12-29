"""Tests for fallback routing, graceful degradation, metrics and error types."""

from __future__ import annotations

import asyncio

import pytest
from test_module_integration import _FakeClient, _FakeResponse

from skylar_api.modules.router import ModuleRouter, ModuleUnavailableError


def _registry_with_two(tmp_path):  # type: ignore[no-untyped-def]
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    r1 = ModuleRecord(
        id="m1",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8810",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    r2 = ModuleRecord(
        id="m2",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8811",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    return ModuleRegistry(version=1, modules=(r1, r2))


def test_fallback_routes_to_second_provider() -> None:
    reg = _registry_with_two(None)
    client = _FakeClient(
        {
            "http://127.0.0.1:8810/capabilities": _FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8811/capabilities": _FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8810/v1/execute": _FakeResponse(503, {"detail": "down"}),
            "http://127.0.0.1:8811/v1/execute": _FakeResponse(200, {"status": "ok"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    result = asyncio.run(router.execute("m1", "x.read", {}))
    assert result.get("status") == "ok"


def test_graceful_degradation_returns_envelope() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m1",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8812",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    reg = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {
            "http://127.0.0.1:8812/capabilities": _FakeResponse(200, {"capabilities": []}),
            "http://127.0.0.1:8812/v1/execute": _FakeResponse(503, {"detail": "down"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    result = asyncio.run(router.execute("m1", "x.read", {}, allow_degraded=True))
    assert result.get("status") == "degraded"


def test_module_unavailable_error_type() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m1",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8813",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    reg = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {
            "http://127.0.0.1:8813/capabilities": _FakeResponse(200, {"capabilities": []}),
            "http://127.0.0.1:8813/v1/execute": _FakeResponse(503, {"detail": "down"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    with pytest.raises(ModuleUnavailableError):
        asyncio.run(router.execute("m1", "x.read", {}))


def test_metrics_recorded() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m1",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8814",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    reg = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {
            "http://127.0.0.1:8814/capabilities": _FakeResponse(200, {"capabilities": []}),
            "http://127.0.0.1:8814/v1/execute": _FakeResponse(200, {"status": "ok"}),
        }
    )
    router = ModuleRouter(reg, client=client, token="tok")
    asyncio.run(router.refresh_index())
    asyncio.run(router.execute("m1", "x.read", {}))
    m = router.metrics()
    assert "m1" in m
    assert m["m1"]["calls"] >= 1


def test_idempotency_conflict_raises() -> None:
    from skylar_api.modules.idempotency import IdempotencyStore

    store = IdempotencyStore()
    store.put("k", {"a": 1}, {"status": "ok"})
    assert store.conflict("k", {"a": 2}) is True
    assert store.conflict("k", {"a": 1}) is False


def test_retry_retries_then_succeeds() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8820",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(max_retries=1),
    )
    registry = ModuleRegistry(version=1, modules=(record,))

    class _RetryClient(_FakeClient if False else object):
        def __init__(self) -> None:
            self.calls: list[str] = []
            self._n = 0

        async def get(self, url, **kwargs):
            self.calls.append(url)
            return _FakeResponse(200, {"capabilities": []})

        async def post(self, url, **kwargs):
            self.calls.append(url)
            self._n += 1
            if self._n == 1:
                return _FakeResponse(500, {"error": "boom"})
            return _FakeResponse(200, {"status": "ok"})

        async def aclose(self):
            return None

    client = _RetryClient()
    router = ModuleRouter(registry, client=client, token="tok")
    import asyncio

    asyncio.run(router.refresh_index())
    result = asyncio.run(router.execute("m", "x.read", {}))
    assert result.get("status") == "ok"
    assert len([c for c in client.calls if "execute" in c]) == 2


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
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8821",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient({"http://127.0.0.1:8821/v1/execute": _FakeResponse(200, {"status": "ok"})})
    seen: list[tuple] = []

    def audit(module_id, capability, state):
        seen.append((module_id, capability, state))

    router = ModuleRouter(registry, client=client, token="tok", audit=audit)
    import asyncio

    asyncio.run(router.execute("m", "x.read", {}))
    assert ("m", "x.read", "ok") in seen


def test_health_lifecycle_emit() -> None:
    from skylar_api.modules.health import HealthPoller
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8822",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient({"http://127.0.0.1:8822/health": _FakeResponse(200, {"status": "ok"})})
    seen: list[tuple] = []

    async def audit(tool, state):
        seen.append((tool, state))

    poller = HealthPoller(registry, client=client, lifecycle_audit=audit)
    import asyncio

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
    import os

    os.environ["SKYLAR_HOME"] = str(tmp_path)
    from skylar_api.modules.registry import load_registry
    from skylar_api.modules.scheduler import ModuleScheduler

    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))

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
        return _FakeProcess()

    monkeypatch.setattr("skylar_api.modules.runtime.start_module", fake_start)
    registry = load_registry(path, skylar_home=tmp_path)
    scheduler = ModuleScheduler(registry, tmp_path, idle_check_s=10.0)
    started = scheduler.start_all()
    assert started == ["parent", "child"]


def test_hot_reload_endpoint(settings_factory, tmp_path, monkeypatch) -> None:
    import pathlib

    from support import AUTH

    path = pathlib.Path(tmp_path) / "modules.yaml"
    path.write_text("version: 1\nmodules: []\n", encoding="utf-8")
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    settings = settings_factory()
    import asyncio as _a

    from support import prepare_database

    _a.run(prepare_database(settings.db_url))
    from fastapi.testclient import TestClient

    from skylar_api.main import create_app

    app = create_app(settings)
    client = TestClient(app, headers=AUTH)
    response = client.post("/api/modules/reload")
    assert response.status_code == 200
    assert response.json()["modules"] == []


def test_per_module_timeout_passed_to_client() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    record = ModuleRecord(
        id="m",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8823",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(timeout_s=7.5, max_retries=0),
    )
    registry = ModuleRegistry(version=1, modules=(record,))

    class _CapturingClient(_FakeClient if False else object):
        def __init__(self) -> None:
            self.timeouts: list = []
            self.calls: list[str] = []

        async def get(self, url, **kwargs):
            self.calls.append(url)
            return _FakeResponse(200, {"capabilities": []})

        async def post(self, url, **kwargs):
            self.calls.append(url)
            self.timeouts.append(kwargs.get("timeout"))
            return _FakeResponse(200, {"status": "ok"})

        async def aclose(self):
            return None

    client = _CapturingClient()
    router = ModuleRouter(registry, client=client, token="tok")
    import asyncio

    asyncio.run(router.refresh_index())
    asyncio.run(router.execute("m", "x.read", {}))
    assert client.timeouts and client.timeouts[0] == 7.5


def test_fallback_exhaustion_raises() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="T", token_hash="", scopes=())
    r1 = ModuleRecord(
        id="m1",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8824",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    r2 = ModuleRecord(
        id="m2",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8825",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(r1, r2))
    client = _FakeClient(
        {
            "http://127.0.0.1:8824/capabilities": _FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8825/capabilities": _FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8824/v1/execute": _FakeResponse(503, {"detail": "down"}),
            "http://127.0.0.1:8825/v1/execute": _FakeResponse(503, {"detail": "down"}),
        }
    )
    from skylar_api.modules.router import ModuleUnavailableError

    router = ModuleRouter(registry, client=client, token="tok")
    import asyncio

    asyncio.run(router.refresh_index())
    with pytest.raises(ModuleUnavailableError):
        asyncio.run(router.execute("m1", "x.read", {}))
