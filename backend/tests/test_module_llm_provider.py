"""Chat through the E03 LLM module (ModuleLLMProvider and engine selection)."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.errors import ProviderError
from core.types import Message
from llm import Router
from skylar_api.adapters.llm import LLMAdapter, ModuleLLMProvider
from skylar_api.main import _build_engine, create_app

ENV = {
    "USE_MODULE_LLM": "1",
    "SKYLAR_NETWORK_ALLOWED": "1",
    "SKYLAR_MODULE_LLM_TOKEN": "t",
}


def _adapter(handler: Any) -> LLMAdapter:
    return LLMAdapter(
        env=ENV,
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )


@pytest.mark.asyncio
async def test_module_provider_complete_uses_sync_execute() -> None:
    seen: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "request_id": "r1",
                "status": "succeeded",
                "capability": "llm.complete",
                "output": {
                    "text": "Hi there",
                    "model": "llama3.2:3b",
                    "provider": "ollama",
                    "usage": {
                        "tokens_in": 3,
                        "tokens_out": 2,
                        "cost_usd": 0.0,
                        "elapsed_ms": 5.0,
                    },
                },
                "warnings": [],
            },
        )

    adapter = _adapter(handler)
    provider = ModuleLLMProvider(adapter, model="llama3.2:3b")
    completion = await provider.complete(
        [Message(role="system", content="sys"), Message(role="user", content="hello")]
    )
    assert completion.text == "Hi there"
    assert completion.model == "llama3.2:3b"
    assert completion.provider == "e03"
    assert completion.usage.prompt_tokens == 3
    assert completion.usage.completion_tokens == 2
    assert seen[0]["capability"] == "llm.complete"
    assert seen[0]["mode"] == "sync"
    assert seen[0]["input"]["model"] == "llama3.2:3b"
    assert "user: hello" in seen[0]["input"]["prompt"]
    await adapter.client.aclose()  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_module_provider_stream_yields_deltas_and_usage() -> None:
    body = (
        'data: {"type": "started", "request_id": "r1", "task_id": "t1"}\n\n'
        'data: {"type": "delta", "task_id": "t1", "delta": "Hel"}\n\n'
        'data: {"type": "delta", "task_id": "t1", "delta": "lo"}\n\n'
        'data: {"type": "done", "task_id": "t1", "output": {"text": "Hello", '
        '"model": "llama3.2:3b"}, "usage": {"tokens_in": 2, "tokens_out": 2, '
        '"cost_usd": 0.0, "elapsed_ms": 3.0}}\n\n'
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, content=body.encode(), headers={"content-type": "text/event-stream"}
        )

    adapter = _adapter(handler)
    provider = ModuleLLMProvider(adapter, model="")
    chunks = [chunk async for chunk in provider.stream([Message(role="user", content="hi")])]
    assert chunks == ["Hel", "lo"]
    assert provider.last_usage is not None
    assert provider.last_usage.completion_tokens == 2
    await adapter.client.aclose()  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_module_provider_stream_raises_on_error_event() -> None:
    body = (
        'data: {"type": "started", "request_id": "r1", "task_id": "t1"}\n\n'
        'data: {"type": "error", "task_id": "t1", "error": {"code": "unavailable", '
        '"message": "the model is busy", "request_id": "r1"}}\n\n'
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, content=body.encode(), headers={"content-type": "text/event-stream"}
        )

    adapter = _adapter(handler)
    provider = ModuleLLMProvider(adapter, model="")
    with pytest.raises(ProviderError, match="the model is busy"):
        [chunk async for chunk in provider.stream([Message(role="user", content="hi")])]
    await adapter.client.aclose()  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_module_provider_maps_module_failure_to_provider_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": {"code": "unavailable", "message": "down"}})

    adapter = _adapter(handler)
    provider = ModuleLLMProvider(adapter, model="")
    with pytest.raises(ProviderError, match="503"):
        await provider.complete([Message(role="user", content="hi")])
    await adapter.client.aclose()  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_module_provider_lists_models_from_catalog() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "request_id": "r1",
                "status": "succeeded",
                "capability": "llm.catalog",
                "output": {"models": [{"name": "llama3.2:3b"}, {"name": "llama3.2:1b"}]},
                "warnings": [],
            },
        )

    adapter = _adapter(handler)
    provider = ModuleLLMProvider(adapter, model="")
    assert await provider.available_models() == ["llama3.2:3b", "llama3.2:1b"]
    await adapter.client.aclose()  # type: ignore[union-attr]


def test_build_engine_selects_e03_only_when_flag_and_network_are_on(tmp_path) -> None:
    on = Settings(
        provider="fake",
        model="fake-1",
        use_module_llm=True,
        network_allowed=True,
        module_token_dir=tmp_path,
        llm_token="llm-token-0123456789abcdef0123",
    )
    engine = _build_engine(on)
    assert isinstance(engine, Router)
    assert engine.routes[0].name == "e03"
    off = _build_engine(Settings(provider="fake", model="fake-1"))
    assert isinstance(off, Router)
    assert off.routes[0].name == "fake"
    gated = _build_engine(
        Settings(
            provider="fake",
            model="fake-1",
            use_module_llm=True,
            network_allowed=False,
            llm_token="llm-token-0123456789abcdef0123",
            module_token_dir=tmp_path,
        )
    )
    assert isinstance(gated, Router)
    assert gated.routes[0].name == "fake"


@pytest.mark.asyncio
async def test_chat_stream_uses_e03_provider(
    monkeypatch: pytest.MonkeyPatch, settings_factory: Any
) -> None:
    import skylar_api.main as main_module

    class FakeAdapter:
        def __init__(self, settings: Any = None, **kwargs: Any) -> None:
            del settings, kwargs
            self.enabled = True

        async def stream_complete(self, prompt: str, *, model=None, request_id=None):
            yield {"type": "started", "request_id": request_id, "task_id": "t1"}
            yield {"type": "delta", "task_id": "t1", "delta": "Hello "}
            yield {"type": "delta", "task_id": "t1", "delta": "from E03"}
            yield {
                "type": "done",
                "task_id": "t1",
                "output": {"text": "Hello from E03", "model": "llama3.2:3b"},
                "usage": {"tokens_in": 1, "tokens_out": 3, "cost_usd": 0.0, "elapsed_ms": 2.0},
            }

        async def complete_prompt(self, prompt: str, *, model=None, request_id=None):
            return {"text": "summary", "model": "llama3.2:3b", "usage": {}}

        async def catalog(self) -> dict[str, Any]:
            return {"models": [{"name": "llama3.2:3b"}]}

    monkeypatch.setattr(main_module, "LLMAdapter", FakeAdapter)
    settings = settings_factory(
        use_module_llm=True,
        network_allowed=True,
        provider="fake",
        model="fake-1",
    )
    await prepare_database(settings.db_url)
    client = TestClient(create_app(settings), headers=AUTH)
    assert client.app.state.provider.routes[0].name == "e03"  # type: ignore[attr-defined]
    with client.stream("POST", "/api/chat", json={"message": "hello"}) as response:
        assert response.status_code == 200
        text = "".join(response.iter_text())
    events = [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]
    deltas = [event["delta"] for event in events if "delta" in event]
    assert deltas == ["Hello ", "from E03"]
    assert any(event.get("done") for event in events)
