"""Tests for capability index, cancellation and idempotency."""

from __future__ import annotations

import asyncio

import pytest
from test_module_integration import _FakeClient, _FakeResponse

from skylar_api.modules.idempotency import IdempotencyStore
from skylar_api.modules.router import ModuleCallError, ModuleRouter


def test_idempotency_returns_cached_result() -> None:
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
        base_url="http://127.0.0.1:8806",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {"http://127.0.0.1:8806/v1/execute": _FakeResponse(200, {"status": "succeeded"})}
    )
    store = IdempotencyStore()
    router = ModuleRouter(registry, client=client, token="tok", idempotency=store)
    first = asyncio.run(router.execute("m", "x.read", {"a": 1}, idempotency_key="k1"))
    second = asyncio.run(router.execute("m", "x.read", {"a": 1}, idempotency_key="k1"))
    assert first == second
    # only one network call
    assert len([c for c in client.calls if "execute" in c]) == 1


def test_idempotency_conflict() -> None:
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
        base_url="http://127.0.0.1:8807",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {"http://127.0.0.1:8807/v1/execute": _FakeResponse(200, {"status": "succeeded"})}
    )
    store = IdempotencyStore()
    router = ModuleRouter(registry, client=client, token="tok", idempotency=store)
    asyncio.run(router.execute("m", "x.read", {"a": 1}, idempotency_key="k2"))
    with pytest.raises(ModuleCallError, match="idempotency conflict"):
        asyncio.run(router.execute("m", "x.read", {"a": 2}, idempotency_key="k2"))


def test_capability_index_and_cancel() -> None:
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
        base_url="http://127.0.0.1:8808",
        start=None,
        auth=auth,
        permissions=ModulePermissions(),
        limits=ModuleLimits(),
    )
    registry = ModuleRegistry(version=1, modules=(record,))
    client = _FakeClient(
        {
            "http://127.0.0.1:8808/capabilities": _FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8808/v1/tasks/t1/cancel": _FakeResponse(
                200, {"status": "cancelling"}
            ),
        }
    )
    router = ModuleRouter(registry, client=client, token="tok")
    index = asyncio.run(router.refresh_index())
    assert index["m"] == ["x.read"]
    assert router.providers("x.read") == ["m"]
    result = asyncio.run(router.cancel_task("m", "t1"))
    assert result.get("status") == "cancelling"
