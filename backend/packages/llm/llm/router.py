"""Choose a provider, enforce the free default, and never let one call hang forever.

The rules are explicit and ordered:

1. Try the local provider first. It is free, so it is always allowed.
2. The cloud provider is only a fallback, and only when `LLM_MODE` is `cloud`
   *and* money is left in `MONTHLY_CLOUD_BUDGET`. A budget of 0 means the cloud
   is never called.
3. Each attempt has a timeout. The first chunk gets a longer one, because it
   also waits for a cold local model to load; the gap between tokens after it is
   a plain stall. Retryable failures are retried with exponential backoff, then
   the next route is tried.
4. A stream that has already produced text is never restarted on another
   provider: the user would see the answer begin twice.

Spend is counted in memory from the usage each provider reports. It resets when
the process restarts; Phase 4 will read the month's total from the database.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from core.config import Settings
from core.errors import ConfigError, ProviderError
from core.types import Message
from llm.cloud import CloudProvider
from llm.providers import FakeProvider, LLMProvider, OllamaProvider
from llm.types import Completion

__all__ = ["Route", "Router", "build_router"]

Sleep = Callable[[float], Awaitable[None]]


@dataclass(frozen=True, slots=True)
class Route:
    """One provider, in priority order."""

    provider: LLMProvider

    @property
    def name(self) -> str:
        return self.provider.name

    @property
    def model(self) -> str:
        return self.provider.model

    @property
    def is_local(self) -> bool:
        return self.provider.is_local


class Router:
    """A provider chain with timeouts, retries, fallback and a spending cap."""

    def __init__(
        self,
        routes: Sequence[Route],
        *,
        local_only: bool = True,
        monthly_budget_usd: float = 0.0,
        timeout_s: float = 60.0,
        first_token_timeout_s: float | None = None,
        retries: int = 1,
        backoff_s: float = 0.5,
        sleep: Sleep = asyncio.sleep,
    ) -> None:
        if not routes:
            raise ConfigError("the router needs at least one provider route")
        self.routes = tuple(routes)
        self.local_only = local_only
        self.monthly_budget_usd = max(monthly_budget_usd, 0.0)
        self.timeout_s = timeout_s
        # Loading a cold model into memory can take minutes and happens before the
        # first token; only the gaps after that are a genuine stall.
        self.first_token_timeout_s = (
            timeout_s if first_token_timeout_s is None else first_token_timeout_s
        )
        self.retries = max(retries, 0)
        self.backoff_s = backoff_s
        self._sleep = sleep
        self._spent_usd = 0.0

    # --- what the rest of the app reads -------------------------------------

    @property
    def name(self) -> str:
        return self.routes[0].name

    @property
    def model(self) -> str:
        return self.routes[0].model

    @property
    def spent_usd(self) -> float:
        return round(self._spent_usd, 6)

    @property
    def remaining_usd(self) -> float:
        return round(self.monthly_budget_usd - self._spent_usd, 6)

    def set_spent(self, amount_usd: float) -> None:
        """Restore this month's total from storage, so a restart cannot reset the cap."""
        self._spent_usd = max(amount_usd, 0.0)

    # --- policy -------------------------------------------------------------

    def _cloud_allowed(self) -> bool:
        return not self.local_only and self.remaining_usd > 0

    def _available(self) -> list[Route]:
        return [route for route in self.routes if route.is_local or self._cloud_allowed()]

    def available_routes(self) -> tuple[Route, ...]:
        """The routes that may answer right now, first choice first."""
        return tuple(self._available())

    def prefer(self, provider: str, model: str) -> None:
        """Give one route this model and make it the first choice.

        Selecting the cloud model on purpose is the only way it stops being a
        fallback; the budget and `local-only` checks still apply on every call.
        """
        for index, route in enumerate(self.routes):
            if route.name != provider:
                continue
            route.provider.model = model
            if index:
                self.routes = (route, *(item for i, item in enumerate(self.routes) if i != index))
            return

    def _unavailable_error(self) -> ConfigError:
        if self.local_only:
            reason = "LLM_MODE is local-only and no local provider is configured"
        elif self.remaining_usd <= 0:
            reason = (
                "the monthly cloud budget is used up "
                f"({self.spent_usd:.4f} of {self.monthly_budget_usd:.2f} USD spent)"
            )
        else:
            reason = "no provider is configured"
        return ConfigError(f"no provider can answer: {reason}")

    def _spend(self, cost_usd: float) -> None:
        self._spent_usd += cost_usd

    def _record(self, provider: LLMProvider) -> None:
        # Streams report usage on the provider; `complete` returns it directly.
        usage = provider.last_usage
        if usage is not None:
            self._spend(usage.cost_usd)

    def _retryable(self, error: ProviderError) -> bool:
        return error.retryable

    async def _backoff(self, attempt: int) -> None:
        await self._sleep(self.backoff_s * 2 ** (attempt - 1))

    # --- calls --------------------------------------------------------------

    async def _first(self, call: Callable[[LLMProvider], Awaitable[Completion]]) -> Completion:
        """One call through the routes, with the timeout, the retries and the spend."""
        routes = self._available()
        if not routes:
            raise self._unavailable_error()
        last_error: ProviderError | None = None
        for route in routes:
            provider = route.provider
            attempt = 0
            while True:
                try:
                    completion = await asyncio.wait_for(call(provider), timeout=self.timeout_s)
                    self._spend(completion.usage.cost_usd)
                    return completion
                except TimeoutError as error:
                    last_error = ProviderError(
                        f"{provider.name} did not answer within {self.timeout_s:g}s",
                        provider=provider.name,
                        retryable=True,
                    )
                    last_error.__cause__ = error
                except ProviderError as error:
                    last_error = error
                if last_error is None or not self._retryable(last_error) or attempt >= self.retries:
                    break
                attempt += 1
                await self._backoff(attempt)
        assert last_error is not None  # every path above sets it before breaking
        raise last_error

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        return await self._first(
            lambda provider: provider.complete(
                messages, temperature=temperature, max_tokens=max_tokens
            )
        )

    async def complete_with_tools(
        self,
        messages: Sequence[Message],
        tools: Sequence[Mapping[str, Any]],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        """Forward the tool definitions, so a local model gets its native protocol."""
        return await self._first(
            lambda provider: provider.complete_with_tools(
                messages, tools, temperature=temperature, max_tokens=max_tokens
            )
        )

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        routes = self._available()
        if not routes:
            raise self._unavailable_error()
        last_error: ProviderError | None = None
        for route in routes:
            provider = route.provider
            attempt = 0
            while True:
                emitted = False
                try:
                    chunks = provider.stream(
                        messages, temperature=temperature, max_tokens=max_tokens
                    )
                    async for chunk in _with_timeout(
                        chunks, self.timeout_s, provider.name, self.first_token_timeout_s
                    ):
                        emitted = True
                        yield chunk
                    self._record(provider)
                    return
                except ProviderError as error:
                    last_error = error
                # Text already reached the user: restarting elsewhere would show
                # the beginning of the answer twice, so stop the whole chain.
                if emitted:
                    assert last_error is not None
                    raise last_error
                if last_error is None or not self._retryable(last_error):
                    break
                if attempt >= self.retries:
                    break
                attempt += 1
                await self._backoff(attempt)
        assert last_error is not None
        raise last_error


async def _with_timeout(
    chunks: AsyncIterator[str],
    timeout_s: float,
    provider: str,
    first_timeout_s: float | None = None,
) -> AsyncIterator[str]:
    """Fail if a provider goes quiet for longer than its allowance.

    The first chunk may take much longer than a token gap, because it also waits
    for the local model to be loaded; `first_timeout_s` is that allowance.
    """
    iterator = chunks.__aiter__()
    allowance = timeout_s if first_timeout_s is None else first_timeout_s
    while True:
        try:
            chunk = await asyncio.wait_for(iterator.__anext__(), timeout=allowance)
        except StopAsyncIteration:
            return
        except TimeoutError as error:
            raise ProviderError(
                f"{provider} did not answer within {allowance:g}s",
                provider=provider,
                retryable=True,
            ) from error
        allowance = timeout_s
        yield chunk


def build_router(settings: Settings, *, cloud: LLMProvider | None = None) -> Router:
    """Turn settings into a route chain: the local model first, cloud only if allowed."""
    # Offline by default: no Ollama call unless the network switch is on.
    if settings.provider == "fake":
        local: LLMProvider = FakeProvider(model=settings.model or "fake-1")
    elif settings.network_allowed:
        local = OllamaProvider(base_url=settings.ollama_url, model=settings.model)
    else:
        local = FakeProvider(model=settings.model or "fake-1")

    routes = [Route(local)]
    key = settings.openai_api_key.get_secret_value()
    if cloud is not None:
        routes.append(Route(cloud))
    elif key and getattr(settings, "network_allowed", False):
        routes.append(
            Route(
                CloudProvider(
                    api_key=key,
                    model=settings.cloud_model,
                    base_url=settings.cloud_base_url,
                )
            )
        )
    return Router(
        routes,
        local_only=settings.llm_mode == "local-only",
        monthly_budget_usd=settings.monthly_cloud_budget,
        first_token_timeout_s=settings.first_token_timeout_s,
    )
