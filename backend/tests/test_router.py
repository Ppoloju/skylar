"""Phase 3.7: timeouts, retries, fallback, the free default and the spending cap."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Sequence

import pytest

from core.config import Settings
from core.errors import ConfigError, ProviderError
from core.types import Message
from llm import Completion, FakeProvider, LLMProvider, Route, Router, Usage, build_router


def _messages() -> list[Message]:
    return [Message(role="user", content="hi")]


class FailingProvider(LLMProvider):
    """Always fails. `partial` lets a stream emit text before the failure."""

    name = "failing"

    def __init__(self, *, retryable: bool = True, partial: str = "") -> None:
        super().__init__("failing-1")
        self.retryable = retryable
        self.partial = partial
        self.calls = 0

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        self.calls += 1
        raise ProviderError("down", provider=self.name, retryable=self.retryable)

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        self.calls += 1
        if self.partial:
            yield self.partial
        raise ProviderError("down", provider=self.name, retryable=self.retryable)


class SlowProvider(LLMProvider):
    """Takes longer than any sensible timeout in a test."""

    name = "slow"

    def __init__(self, delay: float = 1.0) -> None:
        super().__init__("slow-1")
        self.delay = delay

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        await asyncio.sleep(self.delay)
        return Completion("too late", self.model, self.name)

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        await asyncio.sleep(self.delay)
        yield "too late"


class SlowStartProvider(LLMProvider):
    """Answers, but the first chunk may take as long as a cold model load."""

    name = "slow-start"

    def __init__(self, start_delay: float = 0.0, gap: float = 0.0) -> None:
        super().__init__("slow-start-1")
        self.start_delay = start_delay
        self.gap = gap

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        await asyncio.sleep(self.start_delay)
        return Completion("late", self.model, self.name)

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        await asyncio.sleep(self.start_delay)
        yield "late"
        if self.gap:
            await asyncio.sleep(self.gap)
            yield "more"


class FlakyProvider(LLMProvider):
    """Fails a fixed number of times, then answers."""

    name = "flaky"

    def __init__(self, failures: int) -> None:
        super().__init__("flaky-1")
        self.failures = failures
        self.calls = 0

    def _ready(self) -> bool:
        self.calls += 1
        return self.calls > self.failures

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        if not self._ready():
            raise ProviderError("busy", provider=self.name, retryable=True)
        return Completion("recovered", self.model, self.name)

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        if not self._ready():
            raise ProviderError("busy", provider=self.name, retryable=True)
        yield "recovered"


class CostlyProvider(FakeProvider):
    """A stand-in for the cloud route: not local, and it reports a price."""

    name = "cloud-spy"
    is_local = False

    def __init__(self, cost: float = 0.02) -> None:
        super().__init__(reply="from the cloud", model="cloud-1")
        self.cost = cost
        self.calls = 0

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        self.calls += 1
        self.last_usage = Usage(10, 20, cost_usd=self.cost)
        return Completion(self.reply, self.model, self.name, self.last_usage)

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        self.calls += 1
        self.last_usage = Usage(10, 20, cost_usd=self.cost)
        yield self.reply


async def _collect(stream: AsyncIterator[str]) -> list[str]:
    return [chunk async for chunk in stream]


async def test_complete_answers_from_the_first_route() -> None:
    router = Router([Route(FakeProvider("local answer"))])

    completion = await router.complete(_messages())

    assert completion.text == "local answer"
    assert router.name == "fake"


async def test_falls_back_when_the_primary_times_out() -> None:
    # The gate for Phase 3: a slow primary must not stop the answer.
    router = Router(
        [Route(SlowProvider(delay=1.0)), Route(FakeProvider("fallback answer"))],
        timeout_s=0.01,
        retries=0,
    )

    completion = await router.complete(_messages())

    assert completion.text == "fallback answer"


async def test_retryable_failures_retry_with_growing_backoff() -> None:
    slept: list[float] = []

    async def record(delay: float) -> None:
        slept.append(delay)

    provider = FlakyProvider(failures=2)
    router = Router([Route(provider)], retries=2, backoff_s=0.5, sleep=record, timeout_s=5.0)

    completion = await router.complete(_messages())

    assert completion.text == "recovered"
    assert provider.calls == 3
    assert slept == [0.5, 1.0]


async def test_non_retryable_failures_are_not_retried() -> None:
    provider = FailingProvider(retryable=False)
    router = Router([Route(provider)], retries=3)

    with pytest.raises(ProviderError):
        await router.complete(_messages())

    assert provider.calls == 1


async def test_local_only_never_calls_the_cloud() -> None:
    spy = CostlyProvider()
    router = Router([Route(FakeProvider("local answer")), Route(spy)], local_only=True)

    completion = await router.complete(_messages())

    assert completion.text == "local answer"
    assert spy.calls == 0


async def test_zero_budget_blocks_the_cloud() -> None:
    # The free default: a budget of 0 means no cloud calls, whatever the mode says.
    spy = CostlyProvider()
    router = Router(
        [Route(FakeProvider("local answer")), Route(spy)],
        local_only=False,
        monthly_budget_usd=0,
    )

    completion = await router.complete(_messages())

    assert completion.text == "local answer"
    assert spy.calls == 0


async def test_spending_the_budget_stops_the_next_cloud_call() -> None:
    spy = CostlyProvider(cost=0.02)
    router = Router([Route(spy)], local_only=False, monthly_budget_usd=0.01)

    first = await router.complete(_messages())
    assert first.text == "from the cloud"
    assert router.spent_usd == pytest.approx(0.02)

    with pytest.raises(ConfigError) as caught:
        await router.complete(_messages())
    assert "budget" in str(caught.value)
    assert spy.calls == 1


async def test_no_available_route_explains_why() -> None:
    router = Router([Route(CostlyProvider())], local_only=True)

    with pytest.raises(ConfigError) as caught:
        await router.complete(_messages())

    assert "local-only" in str(caught.value)


async def test_stream_falls_back_before_any_text() -> None:
    router = Router(
        [Route(FailingProvider()), Route(FakeProvider("fallback answer"))],
        retries=0,
    )

    chunks = await _collect(router.stream(_messages()))

    assert "".join(chunks).split() == ["fallback", "answer"]


async def test_stream_does_not_restart_after_text_arrived() -> None:
    fallback = FakeProvider("second answer")
    router = Router([Route(FailingProvider(partial="a")), Route(fallback)], retries=0)
    chunks: list[str] = []

    with pytest.raises(ProviderError):
        async for chunk in router.stream(_messages()):
            chunks.append(chunk)

    # Restarting would show the user the beginning of the answer twice.
    assert chunks == ["a"]


async def test_streaming_records_its_cost() -> None:
    spy = CostlyProvider(cost=0.05)
    router = Router([Route(spy)], local_only=False, monthly_budget_usd=1.0)

    assert "".join(await _collect(router.stream(_messages()))) == "from the cloud"
    assert router.spent_usd == pytest.approx(0.05)
    assert router.remaining_usd == pytest.approx(0.95)


async def test_a_cold_model_may_take_longer_than_the_chunk_timeout() -> None:
    # gemma3n:latest needs about 48 s to load, so a 60 s per-chunk timeout that
    # also covered the first token failed the very first message.
    router = Router(
        [Route(SlowStartProvider(start_delay=0.15))],
        timeout_s=0.05,
        first_token_timeout_s=1.0,
        retries=0,
    )

    assert "".join(await _collect(router.stream(_messages()))) == "late"


async def test_a_stall_after_the_first_token_still_fails_at_the_chunk_timeout() -> None:
    router = Router(
        [Route(SlowStartProvider(gap=0.2))],
        timeout_s=0.05,
        first_token_timeout_s=5.0,
        retries=0,
    )

    with pytest.raises(ProviderError) as caught:
        await _collect(router.stream(_messages()))

    # The message names the allowance that actually ran out, not the cold-load one.
    assert "0.05s" in str(caught.value)


def test_build_router_from_settings() -> None:
    local = build_router(Settings(provider="fake", model="fake-1"))
    assert local.name == "fake"
    assert len(local.routes) == 1
    assert local.first_token_timeout_s == 300

    tuned = build_router(Settings(provider="fake", model="fake-1", first_token_timeout_s=90))
    assert tuned.first_token_timeout_s == 90

    with_cloud = build_router(
        Settings(
            provider="fake",
            model="fake-1",
            llm_mode="cloud",
            monthly_cloud_budget=5,
            openai_api_key="sk-test-key",
            network_allowed=True,
        )
    )
    assert [route.name for route in with_cloud.routes] == ["fake", "cloud"]
