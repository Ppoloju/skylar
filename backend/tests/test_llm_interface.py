"""Phase 3.5: `complete()` and `stream()` share one normalised result."""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
import pytest

from core.errors import ConfigError, ProviderError
from core.types import Message
from llm import Completion, FakeProvider, OllamaProvider, build_provider

Handler = Callable[[httpx.Request], httpx.Response]


def _messages() -> list[Message]:
    return [Message(role="user", content="hello there")]


def _provider(handler: Handler) -> OllamaProvider:
    return OllamaProvider(
        "http://ollama.test",
        "llama3.2:1b",
        transport=httpx.MockTransport(handler),
    )


async def test_fake_complete_reports_usage_and_no_cost() -> None:
    completion = await FakeProvider("one two three").complete(_messages())

    assert isinstance(completion, Completion)
    assert completion.provider == "fake"
    assert completion.model == "fake-1"
    assert completion.text == "one two three"
    assert completion.usage.completion_tokens == 3
    assert completion.usage.total_tokens >= 3
    assert completion.usage.cost_usd == 0


async def test_fake_stream_is_plain_text_deltas() -> None:
    deltas = [delta async for delta in FakeProvider("a short reply").stream(_messages())]

    assert "".join(deltas).split() == ["a", "short", "reply"]


async def test_ollama_complete_parses_text_and_tokens() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/chat"
        body = json.loads(request.content)
        assert body["stream"] is False
        assert body["messages"] == [{"role": "user", "content": "hello there"}]
        return httpx.Response(
            200,
            json={
                "model": "llama3.2:1b",
                "message": {"role": "assistant", "content": "hi back"},
                "prompt_eval_count": 4,
                "eval_count": 2,
                "done_reason": "stop",
            },
        )

    completion = await _provider(handler).complete(_messages())

    assert completion.text == "hi back"
    assert completion.provider == "ollama"
    assert completion.usage.prompt_tokens == 4
    assert completion.usage.completion_tokens == 2
    assert completion.usage.cost_usd == 0


async def test_ollama_stream_yields_deltas_until_done() -> None:
    lines = [
        {"message": {"content": "Hel"}},
        {"message": {"content": "lo"}},
        {"message": {"content": ""}, "done": True},
        {"message": {"content": "ignored after done"}},
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["stream"] is True
        text = "\n".join(json.dumps(line) for line in lines) + "\n"
        return httpx.Response(200, text=text)

    deltas = [delta async for delta in _provider(handler).stream(_messages())]

    assert deltas == ["Hel", "lo"]


async def test_ollama_server_error_is_retryable_provider_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="busy")

    with pytest.raises(ProviderError) as caught:
        await _provider(handler).complete(_messages())

    assert caught.value.provider == "ollama"
    assert caught.value.retryable is True


async def test_ollama_connection_failure_is_a_provider_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(ProviderError) as caught:
        await _provider(handler).complete(_messages())

    assert caught.value.retryable is True


def test_build_provider_chooses_by_name() -> None:
    assert isinstance(build_provider("fake", "", "fake-1"), FakeProvider)
    assert isinstance(build_provider("ollama", "http://127.0.0.1:11434", "m"), OllamaProvider)


def test_build_provider_rejects_an_unknown_name() -> None:
    with pytest.raises(ConfigError):
        build_provider("mystery", "", "m")
