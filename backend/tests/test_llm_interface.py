"""Phase 3.5: `complete()` and `stream()` share one normalised result."""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
import pytest

from core.errors import ConfigError, ProviderError
from core.types import Message, MessageToolCall
from llm import Completion, FakeProvider, OllamaProvider, build_provider

Handler = Callable[[httpx.Request], httpx.Response]


def _messages() -> list[Message]:
    return [Message(role="user", content="hello there")]


TOOLS: list[dict[str, object]] = [
    {
        "type": "function",
        "function": {
            "name": "word_count",
            "description": "Count the words in a piece of text.",
            "parameters": {
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
            },
        },
    }
]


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


async def test_ollama_sends_tool_definitions_and_reads_a_native_call() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "model": "llama3.2:1b",
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {"function": {"name": "word_count", "arguments": {"text": "one two"}}}
                    ],
                },
            },
        )

    completion = await _provider(handler).complete_with_tools(_messages(), TOOLS)

    assert seen["tools"] == TOOLS
    assert [call.name for call in completion.tool_calls] == ["word_count"]
    assert completion.tool_calls[0].arguments == {"text": "one two"}
    assert completion.text == ""


async def test_a_native_call_and_its_result_keep_their_wire_fields() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return httpx.Response(200, json={"message": {"content": "3"}})

    messages = [
        Message(role="user", content="count them"),
        Message(
            role="assistant",
            content="",
            tool_calls=(MessageToolCall(name="word_count", arguments={"text": "a b"}),),
        ),
        Message(role="tool", content="2", tool_name="word_count"),
    ]

    await _provider(handler).complete_with_tools(messages, TOOLS)

    sent = seen["messages"]
    assert sent[1]["tool_calls"][0]["function"] == {
        "name": "word_count",
        "arguments": {"text": "a b"},
    }
    assert sent[2] == {"role": "tool", "content": "2", "tool_name": "word_count"}
    # A plain turn gains no new fields.
    assert sent[0] == {"role": "user", "content": "count them"}


async def test_ollama_reads_arguments_sent_as_a_json_string() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "message": {
                    "tool_calls": [
                        {"function": {"name": "word_count", "arguments": '{"text": "one"}'}}
                    ]
                }
            },
        )

    completion = await _provider(handler).complete_with_tools(_messages(), TOOLS)

    assert completion.tool_calls[0].arguments == {"text": "one"}


async def test_a_native_call_with_broken_arguments_is_not_a_call() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "message": {
                    "tool_calls": [
                        {"function": {"name": "word_count", "arguments": "{not json"}},
                        {"function": {"name": "", "arguments": {}}},
                    ]
                }
            },
        )

    completion = await _provider(handler).complete_with_tools(_messages(), TOOLS)

    assert completion.tool_calls == ()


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
