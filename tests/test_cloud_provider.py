"""Phase 3.6: the cloud provider reports text, tokens and money in the same shape."""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
import pytest

from core.errors import ConfigError, ProviderError
from core.types import Message
from llm import CloudProvider

Handler = Callable[[httpx.Request], httpx.Response]

PRICES = {"test-model": (1.0, 2.0)}


def _messages() -> list[Message]:
    return [Message(role="user", content="hello")]


def _provider(handler: Handler) -> CloudProvider:
    return CloudProvider(
        "sk-test-key",
        "test-model",
        base_url="https://cloud.test/v1",
        transport=httpx.MockTransport(handler),
        prices=PRICES,
    )


def test_a_key_is_required() -> None:
    with pytest.raises(ConfigError):
        CloudProvider("", "test-model", prices=PRICES)


def test_an_unpriced_model_is_refused() -> None:
    # Better a start-up error than a silent zero-cost call that eats the budget.
    with pytest.raises(ConfigError) as caught:
        CloudProvider("sk-test-key", "mystery-model")

    assert "mystery-model" in str(caught.value)


async def test_complete_sends_the_key_and_parses_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer sk-test-key"
        body = json.loads(request.content)
        assert body["model"] == "test-model"
        assert body["messages"] == [{"role": "user", "content": "hello"}]
        assert body["stream"] is False
        return httpx.Response(
            200,
            json={
                "model": "test-model",
                "choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 1000, "completion_tokens": 500},
            },
        )

    completion = await _provider(handler).complete(_messages())

    assert completion.text == "hi"
    assert completion.provider == "cloud"
    assert completion.usage.prompt_tokens == 1000
    assert completion.usage.completion_tokens == 500
    # 1000 tokens at 1.0/M plus 500 at 2.0/M.
    assert completion.usage.cost_usd == pytest.approx(0.002)


async def test_stream_yields_deltas_and_records_cost() -> None:
    lines = [
        {"choices": [{"delta": {"content": "Hel"}}]},
        {"choices": [{"delta": {"content": "lo"}}]},
        {"choices": [], "usage": {"prompt_tokens": 1000, "completion_tokens": 500}},
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["stream"] is True
        # Without include_usage the API never reports what the call cost.
        assert body["stream_options"] == {"include_usage": True}
        text = "".join(f"data: {json.dumps(line)}\n\n" for line in lines)
        return httpx.Response(200, text=text + "data: [DONE]\n\n")

    provider = _provider(handler)
    deltas = [delta async for delta in provider.stream(_messages())]

    assert deltas == ["Hel", "lo"]
    assert provider.last_usage is not None
    assert provider.last_usage.cost_usd == pytest.approx(0.002)


async def test_a_bad_key_is_not_retryable() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "bad key"})

    with pytest.raises(ProviderError) as caught:
        await _provider(handler).complete(_messages())

    assert caught.value.retryable is False


async def test_a_server_error_is_retryable() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="busy")

    with pytest.raises(ProviderError) as caught:
        await _provider(handler).complete(_messages())

    assert caught.value.retryable is True
