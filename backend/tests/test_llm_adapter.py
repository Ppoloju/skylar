"""Central status route and adapter for the E03 LLM module."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from research.devpilot_adapter import ModuleDisabled, ModuleUnavailable
from research.llm_adapter import LLMAdapter
from skylar_api.main import create_app


class FakeResponse:
    def __init__(self, status_code: int, body: object) -> None:
        self.status_code = status_code
        self._body = body
        self.text = ""

    def json(self) -> object:
        return self._body


class FakeClient:
    def __init__(self, body: object) -> None:
        self.body = body
        self.calls: list[dict[str, object]] = []

    async def request(self, method: str, url: str, **kwargs: object) -> FakeResponse:
        self.calls.append({"method": method, "url": url, **kwargs})
        return FakeResponse(200, self.body)

    async def get(self, url: str, **kwargs: object) -> FakeResponse:
        self.calls.append({"method": "GET", "url": url, **kwargs})
        return FakeResponse(200, self.body)


@pytest.mark.asyncio
async def test_llm_adapter_is_off_without_network_or_flag() -> None:
    assert LLMAdapter(settings=Settings(network_allowed=False)).enabled is False
    assert LLMAdapter(env={"USE_MODULE_LLM": "1", "SKYLAR_NETWORK_ALLOWED": "0"}).enabled is False
    adapter = LLMAdapter(
        env={"USE_MODULE_LLM": "1", "SKYLAR_NETWORK_ALLOWED": "1"},
        client=FakeClient({"status": "ok", "version": "0.1.0"}),
    )
    assert adapter.enabled is True
    assert (await adapter.health())["status"] == "ok"
    with pytest.raises(ModuleDisabled):
        await LLMAdapter(settings=Settings(network_allowed=False)).health()


@pytest.mark.asyncio
async def test_llm_adapter_rejects_errors() -> None:
    class BadClient(FakeClient):
        async def get(self, url: str, **kwargs: object) -> FakeResponse:
            return FakeResponse(401, {"error": "unauthorized"})

    adapter = LLMAdapter(
        env={"USE_MODULE_LLM": "1", "SKYLAR_NETWORK_ALLOWED": "1"},
        client=BadClient({}),
    )
    with pytest.raises(ModuleUnavailable) as exc_info:
        await adapter.health()
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_llm_health_route_is_disabled_by_default(settings_factory) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    response = client.get("/api/modules/llm/health")
    assert response.status_code == 200
    assert response.json() == {"enabled": False, "status": "disabled"}


@pytest.mark.asyncio
async def test_llm_health_route_returns_capabilities(
    monkeypatch: pytest.MonkeyPatch, settings_factory
) -> None:
    import skylar_api.main as main_module

    class FakeAdapter:
        def __init__(self, settings=None, **kwargs) -> None:
            self.enabled = True

        async def health(self) -> dict[str, object]:
            return {"status": "ok", "version": "0.1.0"}

        async def capabilities(self) -> dict[str, object]:
            return {"capabilities": [{"name": "llm.catalog"}, {"name": "llm.complete"}]}

    monkeypatch.setattr(main_module, "LLMAdapter", FakeAdapter)
    settings = settings_factory(network_allowed=True)
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    response = client.get("/api/modules/llm/health")
    assert response.status_code == 200
    assert response.json()["capabilities"] == ["llm.catalog", "llm.complete"]
