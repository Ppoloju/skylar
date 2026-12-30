"""Tests for the new modular integration pieces."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import (
    AUTH,
    FakeClient,
    FakeResponse,
    module_record,
    module_registry,
    prepare_database,
)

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


def test_health_poller_records_ok_and_down() -> None:
    registry = module_registry(module_record("m1", "http://127.0.0.1:8801"))
    client = FakeClient({"http://127.0.0.1:8801/health": FakeResponse(200, {"status": "ok"})})
    poller = HealthPoller(registry, client=client, interval_s=10.0)
    asyncio.run(poller.poll_once())
    h = poller.status("m1")
    assert h.status == "ok"
    assert h.http_status == 200


def test_health_poller_records_down_on_exception() -> None:
    registry = module_registry(module_record("m2", "http://127.0.0.1:8802"))

    class _BoomClient(FakeClient):
        async def get(self, url: str, **kwargs: Any) -> FakeResponse:
            raise RuntimeError("boom")

    poller = HealthPoller(registry, client=_BoomClient(), interval_s=10.0)
    asyncio.run(poller.poll_once())
    h = poller.status("m2")
    assert h.status == "down"


def test_router_execute_success() -> None:
    registry = module_registry(module_record("m3", "http://127.0.0.1:8803"))
    client = FakeClient(
        {
            "http://127.0.0.1:8803/v1/execute": FakeResponse(
                200, {"status": "succeeded", "output": {"ok": True}}
            )
        }
    )
    router = ModuleRouter(registry, client=client, token="tok")
    result = asyncio.run(router.execute("m3", "example.read", {"x": 1}))
    assert result["status"] == "succeeded"


def test_router_rejects_disabled_module() -> None:
    registry = module_registry(module_record("m4", "http://127.0.0.1:8804", enabled=False))
    router = ModuleRouter(registry, client=FakeClient(), token="tok")
    with pytest.raises(ModuleCallError):
        asyncio.run(router.execute("m4", "example.read"))


def test_router_circuit_blocks_after_failures() -> None:
    registry = module_registry(module_record("m5", "http://127.0.0.1:8805"))
    client = FakeClient({"http://127.0.0.1:8805/v1/execute": FakeResponse(500, {"error": "boom"})})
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
    asyncio.run(prepare_database(settings.db_url))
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
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings)
    client = TestClient(app, headers=AUTH)
    response = client.get("/api/modules/capabilities")
    assert response.status_code == 200
    assert "index" in response.json()
