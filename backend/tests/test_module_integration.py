"""Tests for the new modular integration pieces."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from skylar_api.main import create_app
from skylar_api.modules.circuit import CircuitBreaker, CircuitBreakerRegistry
from skylar_api.modules.health import HealthPoller
from skylar_api.modules.router import ModuleCallError, ModuleRouter


def test_circuit_breaker_opens_after_threshold() -> None:
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout_s=10.0)
    assert breaker.allow_request() is True
    breaker.record_failure()
    assert breaker.state.value == "closed"
    breaker.record_failure()
    assert breaker.state.value == "open"
    assert breaker.allow_request() is False
    breaker.record_success()
    assert breaker.state.value == "closed"


def test_circuit_breaker_half_open_recovery() -> None:
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout_s=0.0)
    breaker.record_failure()
    assert breaker.state.value == "open"
    # recovery timeout elapsed
    assert breaker.allow_request() is True
    assert breaker.state.value == "half_open"
    breaker.record_failure()
    assert breaker.state.value == "open"


def test_circuit_registry_creates_per_module() -> None:
    reg = CircuitBreakerRegistry(failure_threshold=3, recovery_timeout_s=5.0)
    a = reg.get("m1")
    b = reg.get("m1")
    assert a is b
    assert "m1" in reg.all()


class _FakeResponse:
    def __init__(self, status_code: int, payload: Any = None) -> None:
        self.status_code = status_code
        self._payload = payload

    def json(self) -> Any:
        return self._payload


class _FakeClient:
    def __init__(self, responses: dict[str, _FakeResponse]) -> None:
        self.responses = responses
        self.calls: list[str] = []

    async def get(self, url: str, **kwargs: Any) -> _FakeResponse:
        self.calls.append(url)
        return self.responses.get(url, _FakeResponse(404))

    async def post(self, url: str, **kwargs: Any) -> _FakeResponse:
        self.calls.append(url)
        return self.responses.get(url, _FakeResponse(404))

    async def aclose(self) -> None:
        return None


def test_health_poller_records_ok_and_down() -> None:
    from skylar_api.modules.registry import ModuleAuth, ModuleRecord, ModuleRegistry

    auth = ModuleAuth(token_env="SKYLAR_MODULE_M1_TOKEN", token_hash="", scopes=())
    record = ModuleRecord(
        id="m1",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8801",
        start=None,
        auth=auth,
        permissions=__import__(
            "skylar_api.modules.registry", fromlist=["ModulePermissions"]
        ).ModulePermissions(),
        limits=__import__("skylar_api.modules.registry", fromlist=["ModuleLimits"]).ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient({"http://127.0.0.1:8801/health": _FakeResponse(200, {"status": "ok"})})
    poller = HealthPoller(registry, client=client, interval_s=10.0)
    asyncio.run(poller.poll_once())
    h = poller.status("m1")
    assert h.status == "ok"
    assert h.http_status == 200


def test_health_poller_records_down_on_exception() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="SKYLAR_MODULE_M2_TOKEN", token_hash="", scopes=())
    record = ModuleRecord(
        id="m2",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8802",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))

    class _BoomClient(_FakeClient):
        async def get(self, url: str, **kwargs: Any) -> _FakeResponse:
            raise RuntimeError("boom")

    poller = HealthPoller(registry, client=_BoomClient({}), interval_s=10.0)
    asyncio.run(poller.poll_once())
    h = poller.status("m2")
    assert h.status == "down"


def test_router_execute_success() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="SKYLAR_MODULE_M3_TOKEN", token_hash="", scopes=())
    record = ModuleRecord(
        id="m3",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8803",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {
            "http://127.0.0.1:8803/v1/execute": _FakeResponse(
                200, {"status": "succeeded", "output": {"ok": True}}
            )
        }
    )
    router = ModuleRouter(registry, client=client, token="tok")
    result = asyncio.run(router.execute("m3", "example.read", {"x": 1}))
    assert result["status"] == "succeeded"


def test_router_rejects_disabled_module() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="SKYLAR_MODULE_M4_TOKEN", token_hash="", scopes=())
    record = ModuleRecord(
        id="m4",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=False,
        transport="http",
        base_url="http://127.0.0.1:8804",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    router = ModuleRouter(registry, client=_FakeClient({}), token="tok")
    with pytest.raises(ModuleCallError):
        asyncio.run(router.execute("m4", "example.read"))


def test_router_circuit_blocks_after_failures() -> None:
    from skylar_api.modules.registry import (
        ModuleAuth,
        ModuleLimits,
        ModulePermissions,
        ModuleRecord,
        ModuleRegistry,
    )

    auth = ModuleAuth(token_env="SKYLAR_MODULE_M5_TOKEN", token_hash="", scopes=())
    record = ModuleRecord(
        id="m5",
        repo="r",
        version="0.1.0",
        contract=">=1.0 <2.0",
        enabled=True,
        transport="http",
        base_url="http://127.0.0.1:8805",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {"http://127.0.0.1:8805/v1/execute": _FakeResponse(500, {"error": "boom"})}
    )
    circuits = CircuitBreakerRegistry(failure_threshold=1, recovery_timeout_s=100.0)
    router = ModuleRouter(registry, client=client, token="tok", circuits=circuits)
    with pytest.raises(ModuleCallError):
        asyncio.run(router.execute("m5", "example.read"))
    # second call blocked by open circuit
    with pytest.raises(Exception, match="circuit open"):
        asyncio.run(router.execute("m5", "example.read"))


def test_registry_api_list_empty(
    settings_factory: Any, tmp_path: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    import pathlib

    path = pathlib.Path(tmp_path) / "modules.yaml"
    path.write_text("version: 1\nmodules: []\n", encoding="utf-8")
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    settings = settings_factory()
    import asyncio as _a

    _a.run(prepare_database(settings.db_url))
    app = create_app(settings)
    client = TestClient(app, headers=AUTH)
    response = client.get("/api/modules")
    assert response.status_code == 200
    assert response.json()["modules"] == []
    health = client.get("/api/modules/unknown/health")
    assert health.status_code == 200
    assert health.json()["status"] == "unknown"


def test_capability_index_route_not_shadowed(
    settings_factory: Any, tmp_path: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    import pathlib

    path = pathlib.Path(tmp_path) / "modules.yaml"
    path.write_text("version: 1\nmodules: []\n", encoding="utf-8")
    monkeypatch.setattr("skylar_api.modules.registry.REGISTRY_PATH", path)
    monkeypatch.setenv("SKYLAR_HOME", str(tmp_path))
    settings = settings_factory()
    import asyncio as _a

    _a.run(prepare_database(settings.db_url))
    app = create_app(settings)
    client = TestClient(app, headers=AUTH)
    response = client.get("/api/modules/capabilities")
    assert response.status_code == 200
    assert "index" in response.json()
