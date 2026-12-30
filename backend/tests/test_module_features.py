"""Tests for capability index, cancellation and idempotency."""

from __future__ import annotations

import asyncio

import pytest
from support import FakeClient, FakeResponse, module_record, module_registry

from skylar_api.modules.idempotency import IdempotencyStore
from skylar_api.modules.router import ModuleCallError, ModuleRouter


def test_idempotency_returns_cached_result() -> None:
    registry = module_registry(module_record("m", "http://127.0.0.1:8806"))
    client = FakeClient(
        {"http://127.0.0.1:8806/v1/execute": FakeResponse(200, {"status": "succeeded"})}
    )
    store = IdempotencyStore()
    router = ModuleRouter(registry, client=client, token="tok", idempotency=store)
    first = asyncio.run(router.execute("m", "x.read", {"a": 1}, idempotency_key="k1"))
    second = asyncio.run(router.execute("m", "x.read", {"a": 1}, idempotency_key="k1"))
    assert first == second
    # only one network call
    assert len([c for c in client.calls if "execute" in c]) == 1


def test_idempotency_conflict() -> None:
    registry = module_registry(module_record("m", "http://127.0.0.1:8807"))
    client = FakeClient(
        {"http://127.0.0.1:8807/v1/execute": FakeResponse(200, {"status": "succeeded"})}
    )
    store = IdempotencyStore()
    router = ModuleRouter(registry, client=client, token="tok", idempotency=store)
    asyncio.run(router.execute("m", "x.read", {"a": 1}, idempotency_key="k2"))
    with pytest.raises(ModuleCallError, match="idempotency conflict"):
        asyncio.run(router.execute("m", "x.read", {"a": 2}, idempotency_key="k2"))


def test_capability_index_and_cancel() -> None:
    registry = module_registry(module_record("m", "http://127.0.0.1:8808"))
    client = FakeClient(
        {
            "http://127.0.0.1:8808/capabilities": FakeResponse(
                200, {"capabilities": [{"name": "x.read"}]}
            ),
            "http://127.0.0.1:8808/v1/tasks/t1/cancel": FakeResponse(200, {"status": "cancelling"}),
        }
    )
    router = ModuleRouter(registry, client=client, token="tok")
    index = asyncio.run(router.refresh_index())
    assert index["m"] == ["x.read"]
    assert router.providers("x.read") == ["m"]
    result = asyncio.run(router.cancel_task("m", "t1"))
    assert result.get("status") == "cancelling"
