"""The one model interface, plus the local provider and the offline fake.

Callers never see vendor JSON: every provider answers `complete()` with a
`Completion` (text, model, token counts, cost) and streams plain text deltas from
`stream()`. Cloud providers join in Phase 3.6 behind the same two methods.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Sequence
from typing import Any

import httpx

from core.config import DEFAULT_MODEL
from core.errors import ConfigError, ProviderError
from core.types import Message
from llm.types import Completion, Usage

__all__ = [
    "FakeProvider",
    "LLMProvider",
    "OllamaProvider",
    "build_provider",
    "http_provider_error",
]


def http_provider_error(error: httpx.HTTPError, provider: str) -> ProviderError:
    """Translate a network failure into one type, with `retryable` set honestly."""
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        # 5xx and 429 may pass on the next try; a 4xx usually means a bad key or model.
        return ProviderError(
            f"{provider} returned HTTP {status}",
            provider=provider,
            retryable=status >= 500 or status == 429,
        )
    # Timeouts and connection failures may work on the next try.
    return ProviderError(f"{provider} unreachable: {error}", provider=provider, retryable=True)


class LLMProvider(ABC):
    """Anything that can answer once (`complete`) or token by token (`stream`)."""

    name: str = "base"
    # Local models are free and stay on this machine; only they are always allowed.
    is_local: bool = True

    def __init__(self, model: str = "") -> None:
        self.model = model
        # Filled in by `complete()` or at the end of `stream()`, so the router can
        # count tokens and money even for a streamed answer.
        self.last_usage: Usage | None = None

    @abstractmethod
    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        """Answer in one piece, with usage data."""

    @abstractmethod
    def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """Answer as text deltas, so the page can render them while they are made."""

    async def available_models(self) -> list[str]:
        """The models this provider can answer with right now.

        Overridden by providers that know more than their configured model.
        """
        return [self.model] if self.model else []


def _prompt_tokens(messages: Sequence[Message]) -> int:
    """A rough count for the fake: the real number comes from the provider."""
    return sum(len(message.content.split()) for message in messages)


class FakeProvider(LLMProvider):
    """Offline provider for tests: streams a known reply, needs no network."""

    name = "fake"

    def __init__(
        self,
        reply: str = "Hello from the fake model. No network needed.",
        model: str = "fake-1",
    ) -> None:
        super().__init__(model)
        self.reply = reply

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        del temperature, max_tokens
        usage = Usage(
            prompt_tokens=_prompt_tokens(messages),
            completion_tokens=len(self.reply.split()),
        )
        self.last_usage = usage
        return Completion(
            text=self.reply,
            model=self.model,
            provider=self.name,
            usage=usage,
        )

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        self.last_usage = Usage(
            prompt_tokens=_prompt_tokens(messages),
            completion_tokens=len(self.reply.split()),
        )
        for word in self.reply.split(" "):
            yield f"{word} "


class OllamaProvider(LLMProvider):
    """Talks to a local Ollama server. Costs nothing and never leaves the machine."""

    name = "ollama"

    def __init__(
        self,
        base_url: str,
        model: str = DEFAULT_MODEL,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(model)
        self.base_url = base_url.rstrip("/")
        self._transport = transport
        # A model that never answers must fail instead of hanging the request
        # forever. The read timeout applies between streamed chunks, not to the
        # whole answer, and it outlasts the router's cold-load allowance so that
        # a slow first token is reported by the router, not by the transport.
        self._timeout = httpx.Timeout(connect=5.0, read=330.0, write=10.0, pool=5.0)

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=self._timeout, transport=self._transport)

    def _options(self, temperature: float, max_tokens: int | None) -> dict[str, Any]:
        options: dict[str, Any] = {"temperature": temperature}
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        return options

    def _payload(
        self,
        messages: Sequence[Message],
        *,
        stream: bool,
        temperature: float,
        max_tokens: int | None,
    ) -> dict[str, Any]:
        return {
            "model": self.model,
            "messages": [
                {"role": message.role, "content": message.content} for message in messages
            ],
            "stream": stream,
            "options": self._options(temperature, max_tokens),
        }

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        payload = self._payload(
            messages, stream=False, temperature=temperature, max_tokens=max_tokens
        )
        try:
            async with self._client() as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as error:
            raise http_provider_error(error, self.name) from error
        except ValueError as error:  # not JSON
            raise ProviderError(
                "ollama sent a response that is not JSON", provider=self.name
            ) from error

        message = data.get("message") or {}
        return Completion(
            text=str(message.get("content", "")),
            model=str(data.get("model", self.model)),
            provider=self.name,
            usage=Usage(
                prompt_tokens=int(data.get("prompt_eval_count", 0)),
                completion_tokens=int(data.get("eval_count", 0)),
                cost_usd=0.0,
            ),
            finish_reason=str(data.get("done_reason", "stop")),
        )

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        payload = self._payload(
            messages, stream=True, temperature=temperature, max_tokens=max_tokens
        )
        usage = Usage()
        try:
            async with (
                self._client() as client,
                client.stream("POST", f"{self.base_url}/api/chat", json=payload) as response,
            ):
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        chunk = json.loads(line)
                    except ValueError as error:
                        raise ProviderError(
                            "ollama sent a stream line that is not JSON", provider=self.name
                        ) from error
                    content = chunk.get("message", {}).get("content", "")
                    if content:
                        yield str(content)
                    if chunk.get("done"):
                        # Ollama reports counts only on the final line.
                        usage = Usage(
                            prompt_tokens=int(chunk.get("prompt_eval_count", 0)),
                            completion_tokens=int(chunk.get("eval_count", 0)),
                        )
                        break
        except httpx.HTTPError as error:
            raise http_provider_error(error, self.name) from error
        self.last_usage = usage

    async def available_models(self) -> list[str]:
        """The tags Ollama has pulled, or the configured model if it cannot say."""
        names: set[str] = set()
        try:
            async with self._client() as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
            items = data.get("models") if isinstance(data, dict) else None
            if isinstance(items, list):
                names = {
                    str(item.get("name", "")).strip() for item in items if isinstance(item, dict)
                }
        except (httpx.HTTPError, ValueError):
            pass
        names.discard("")
        return sorted(names) or ([self.model] if self.model else [])


def build_provider(provider: str, base_url: str, model: str) -> LLMProvider:
    """Pick the provider named in the settings, defaulting to the local one."""
    if provider == "fake":
        return FakeProvider(model=model or "fake-1")
    if provider != "ollama":
        raise ConfigError(f"unknown provider {provider!r}; use 'ollama' or 'fake'")
    if not model:
        raise ConfigError("OLLAMA_MODEL is empty; set it in .env or the environment")
    return OllamaProvider(base_url=base_url, model=model)
