"""A cloud provider behind the same two methods as the local one.

Speaks the OpenAI-style `/chat/completions` API, which several vendors copy, so a
different endpoint only needs a different `base_url`. It costs money, so it also
reports spend: the router refuses to use it without a budget and a key.

Prices are US dollars per million tokens and are configuration, not truth: they
change, so a model must appear in the table before it can be used. That turns a
silent mis-billing into a readable start-up error.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Mapping, Sequence
from typing import Any

import httpx

from core.config import DEFAULT_CLOUD_BASE_URL, DEFAULT_CLOUD_MODEL
from core.errors import ConfigError, ProviderError
from core.types import Message
from llm.providers import LLMProvider, http_provider_error
from llm.types import Completion, Usage

__all__ = ["DEFAULT_PRICES", "CloudProvider"]

# USD per million tokens, (input, output). Check these before trusting a bill.
DEFAULT_PRICES: dict[str, tuple[float, float]] = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
}


class CloudProvider(LLMProvider):
    """Answers from a paid API. Never used unless the router allows it."""

    name = "cloud"
    is_local = False

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_CLOUD_MODEL,
        *,
        base_url: str = DEFAULT_CLOUD_BASE_URL,
        transport: httpx.AsyncBaseTransport | None = None,
        prices: Mapping[str, tuple[float, float]] | None = None,
    ) -> None:
        key = api_key.strip()
        if not key:
            raise ConfigError("cloud calls need a key; set OPENAI_API_KEY or stay local-only")
        super().__init__(model)
        table = dict(DEFAULT_PRICES if prices is None else prices)
        if model not in table:
            raise ConfigError(
                f"no price is listed for cloud model {model!r}; add it to the price table "
                "or choose a different OPENAI_MODEL"
            )
        self._api_key = key
        self.base_url = base_url.rstrip("/")
        self._input_price, self._output_price = table[model]
        self._transport = transport
        self._timeout = httpx.Timeout(connect=5.0, read=120.0, write=20.0, pool=5.0)

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=self._timeout, transport=self._transport)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._api_key}"}

    def _payload(
        self,
        messages: Sequence[Message],
        *,
        stream: bool,
        temperature: float,
        max_tokens: int | None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": message.role, "content": message.content} for message in messages
            ],
            "temperature": temperature,
            "stream": stream,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if stream:
            # Without this the API omits token counts, and the budget cannot add up.
            payload["stream_options"] = {"include_usage": True}
        return payload

    def _cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        cost = (
            prompt_tokens * self._input_price + completion_tokens * self._output_price
        ) / 1_000_000
        return round(cost, 6)

    def _usage(self, raw: Mapping[str, Any] | None) -> Usage:
        data = raw or {}
        prompt_tokens = int(data.get("prompt_tokens", 0))
        completion_tokens = int(data.get("completion_tokens", 0))
        return Usage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=self._cost(prompt_tokens, completion_tokens),
        )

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
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=self._headers(),
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as error:
            raise http_provider_error(error, self.name) from error
        except ValueError as error:
            raise ProviderError(
                "cloud API sent a response that is not JSON", provider=self.name
            ) from error

        choices = data.get("choices") or [{}]
        message = choices[0].get("message") or {}
        usage = self._usage(data.get("usage"))
        self.last_usage = usage
        return Completion(
            text=str(message.get("content", "")),
            model=str(data.get("model", self.model)),
            provider=self.name,
            usage=usage,
            finish_reason=str(choices[0].get("finish_reason", "stop")),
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
                client.stream(
                    "POST",
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=self._headers(),
                ) as response,
            ):
                response.raise_for_status()
                async for line in response.aiter_lines():
                    line = line.strip()
                    if not line.startswith("data:"):
                        continue
                    data = line.removeprefix("data:").strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                    except ValueError as error:
                        raise ProviderError(
                            "cloud API sent a stream line that is not JSON", provider=self.name
                        ) from error
                    if chunk.get("usage"):
                        usage = self._usage(chunk["usage"])
                    for choice in chunk.get("choices") or []:
                        content = (choice.get("delta") or {}).get("content")
                        if content:
                            yield str(content)
        except httpx.HTTPError as error:
            raise http_provider_error(error, self.name) from error
        self.last_usage = usage
