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
