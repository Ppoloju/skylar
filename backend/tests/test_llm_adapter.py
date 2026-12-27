"""Central status route and adapter for the E03 LLM module."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from research.devpilot_adapter import ModuleDisabled, ModuleUnavailable
from skylar_api.adapters.llm import LLMAdapter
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
    assert LLMAdapter(settings=Settings(network_allowed=True)).enabled is False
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
async def test_llm_adapter_reads_settings_configuration(tmp_path) -> None:
    settings = Settings(
        use_module_llm=True,
        network_allowed=True,
        llm_base_url="http://127.0.0.1:8899/",
        llm_token="llm-legacy-token-0123456789",
        module_token_dir=tmp_path / "tokens",
    )
    adapter = LLMAdapter(settings=settings)
    assert adapter.enabled is True
    assert adapter.base_url == "http://127.0.0.1:8899"
    assert adapter.token == "llm-legacy-token-0123456789"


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
    events = client.get("/api/audit").json()["events"]
    assert any(
        event["tool"] == "module.llm.health" and event["state"] == "disabled" for event in events
    )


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
    events = client.get("/api/audit").json()["events"]
    assert any(event["tool"] == "module.llm.health" and event["state"] == "ok" for event in events)


@pytest.mark.asyncio
async def test_llm_stream_complete_passes_module_sse_through() -> None:
    import json

    import httpx

    seen: list[dict[str, object]] = []
    body = (
        'data: {"type": "started", "request_id": "r1", "task_id": null}\n\n'
        'data: {"type": "delta", "task_id": "t1", "delta": "Hel"}\n\n'
        'data: {"type": "delta", "task_id": "t1", "delta": "lo"}\n\n'
        'data: {"type": "done", "task_id": "t1", "output": {"text": "Hello"}}\n\n'
    )

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(
            200, content=body.encode(), headers={"content-type": "text/event-stream"}
        )

    adapter = LLMAdapter(
        env={
            "USE_MODULE_LLM": "1",
            "SKYLAR_NETWORK_ALLOWED": "1",
            "SKYLAR_MODULE_LLM_TOKEN": "t",
        },
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    events = [event async for event in adapter.stream_complete("hi", model=None)]
    assert [event["type"] for event in events] == ["started", "delta", "delta", "done"]
    assert seen[0]["mode"] == "stream"
    assert seen[0]["capability"] == "llm.complete"
    assert seen[0]["input"] == {"prompt": "hi"}
    await adapter.client.aclose()


@pytest.mark.asyncio
async def test_llm_adapter_cancel_task_posts_to_module() -> None:
    import httpx

    seen: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path))
        return httpx.Response(202, json={"status": "accepted", "task_id": "tsk-1"})

    adapter = LLMAdapter(
        env={
            "USE_MODULE_LLM": "1",
            "SKYLAR_NETWORK_ALLOWED": "1",
            "SKYLAR_MODULE_LLM_TOKEN": "t",
        },
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    result = await adapter.cancel_task("tsk-1")
    assert result["status"] == "accepted"
    assert seen == [("POST", "/v1/tasks/tsk-1/cancel")]
    await adapter.client.aclose()


@pytest.mark.asyncio
async def test_llm_complete_stream_route_forwards_events(
    monkeypatch: pytest.MonkeyPatch, settings_factory
) -> None:
    import json

    import skylar_api.main as main_module

    class FakeAdapter:
        def __init__(self, settings=None, **kwargs) -> None:
            self.enabled = True

        async def stream_complete(self, prompt: str, *, model=None, request_id=None):
            yield {"type": "started", "request_id": request_id, "task_id": None}
            yield {"type": "delta", "task_id": "t1", "delta": "Hello"}
            yield {"type": "done", "task_id": "t1", "output": {"text": prompt}}

    monkeypatch.setattr(main_module, "LLMAdapter", FakeAdapter)
    settings = settings_factory(network_allowed=True)
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    with client.stream(
        "POST", "/api/modules/llm/complete/stream", json={"prompt": "hi"}
    ) as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())
    events = [json.loads(line[6:]) for line in body.splitlines() if line.startswith("data: ")]
    assert [event["type"] for event in events] == ["started", "delta", "done"]
    assert events[-1]["output"]["text"] == "hi"
    audit = client.get("/api/audit").json()["events"]
    stream_event = next(
        event for event in audit if event["tool"] == "module.llm.stream" and event["state"] == "ok"
    )
    assert stream_event["inputs_summary"] == "default"
    assert "hi" not in stream_event["inputs_summary"]
