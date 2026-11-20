"""Where the words come from: Ollama on this machine, or a fake for tests.

Phase 3 turns this into the full `LLMProvider` interface with routing, retries and
cost caps. The skeleton only needs one method: stream the answer as it arrives.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any, Protocol

import httpx

Message = dict[str, str]


class LLMProvider(Protocol):
    """Anything that can stream a reply to a list of chat messages."""

    name: str

    def stream(self, messages: list[Message]) -> AsyncIterator[str]: ...


class FakeProvider:
    """Offline provider for tests: streams a known reply, needs no network."""

    name = "fake"

    def __init__(self, reply: str = "Hello from the fake model. No network needed.") -> None:
        self.reply = reply

    async def stream(self, messages: list[Message]) -> AsyncIterator[str]:
        for word in self.reply.split(" "):
            yield f"{word} "


class OllamaProvider:
    """Streams from a local Ollama server."""

    name = "ollama"

    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def stream(self, messages: list[Message]) -> AsyncIterator[str]:
        payload: dict[str, Any] = {"model": self.model, "messages": messages, "stream": True}
        # A model that never answers must fail instead of hanging the request forever.
        # The read timeout applies between streamed chunks, not to the whole answer.
        timeout = httpx.Timeout(connect=5.0, read=120.0, write=10.0, pool=5.0)
        async with (
            httpx.AsyncClient(timeout=timeout) as client,
            client.stream("POST", f"{self.base_url}/api/chat", json=payload) as response,
        ):
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.strip():
                    continue
                chunk = json.loads(line)
                content = chunk.get("message", {}).get("content", "")
                if content:
                    yield str(content)
                if chunk.get("done"):
                    break


def build_provider(provider: str, base_url: str, model: str) -> LLMProvider:
    """Pick the provider named in the settings, defaulting to the local one."""
    if provider == "fake":
        return FakeProvider()
    if provider != "ollama":
        raise ValueError(f"unknown provider {provider!r}; use 'ollama' or 'fake'")
    if not model:
        raise ValueError("OLLAMA_MODEL is empty; set it in .env or the environment")
    return OllamaProvider(base_url=base_url, model=model)
