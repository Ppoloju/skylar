"""Phase 4.7: a sliding window, plus a summary of what fell out of it."""

from __future__ import annotations

from typing import Any

from support import prepare_database

from core.errors import ProviderError
from core.types import Message
from llm import FakeProvider
from skylar_api.context import _trim_by_chars, build_context
from skylar_api.db import Database


class CountingProvider(FakeProvider):
    """Counts summarising calls, so the test can prove they are not repeated."""

    def __init__(self, text: str = "summary text") -> None:
        super().__init__(text)
        self.completions = 0

    async def complete(self, messages: Any, **kwargs: Any) -> Any:
        self.completions += 1
        return await super().complete(messages, **kwargs)


class FailingProvider(FakeProvider):
    async def complete(self, messages: Any, **kwargs: Any) -> Any:
        raise ProviderError("summary model is down")


async def _seeded(settings: Any, count: int) -> Database:
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    for index in range(count):
        role = "user" if index % 2 == 0 else "assistant"
        await database.add_message("chat", role, f"m{index}")
    return database


async def test_the_window_keeps_the_newest_turns_and_summarises_the_rest(
    settings_factory: Any,
) -> None:
    settings = settings_factory(context_window=4)
    database = await _seeded(settings, 8)
    provider = CountingProvider()

    history = await build_context(
        database, provider, "chat", prompt="system", window=4, max_chars=24_000
    )

    assert history[0].content == "system"
    assert "summary text" in history[1].content
    assert [message.content for message in history[2:]] == ["m4", "m5", "m6", "m7"]
    assert provider.completions == 1

    conversation = await database.get_or_create_conversation("chat")
    assert conversation.summary == "summary text"
    assert conversation.summary_through_id == 4
    await database.dispose()


async def test_a_summary_is_reused_instead_of_recomputed(settings_factory: Any) -> None:
    settings = settings_factory(context_window=4)
    database = await _seeded(settings, 8)
    provider = CountingProvider()

    await build_context(database, provider, "chat", prompt="system", window=4, max_chars=24_000)
    await build_context(database, provider, "chat", prompt="system", window=4, max_chars=24_000)

    assert provider.completions == 1
    await database.dispose()


async def test_a_failing_summary_never_breaks_the_chat(settings_factory: Any) -> None:
    settings = settings_factory(context_window=4)
    database = await _seeded(settings, 8)

    history = await build_context(
        database, FailingProvider("unused"), "chat", prompt="system", window=4, max_chars=24_000
    )

    assert history[0].content == "system"
    assert len(history) == 5
    assert [message.content for message in history[1:]] == ["m4", "m5", "m6", "m7"]
    await database.dispose()


async def test_the_character_cap_drops_oldest_and_keeps_the_newest(settings_factory: Any) -> None:
    settings = settings_factory(context_window=10)
    await prepare_database(settings.db_url)
    database = Database(settings.db_url)
    for index in range(5):
        await database.add_message("chat", "user", f"{index}" + "x" * 100)

    history = await build_context(
        database, FakeProvider("unused"), "chat", prompt="s", window=10, max_chars=400
    )

    assert history[0].content == "s"
    assert history[-1].content.startswith("4")
    assert sum(len(message.content) for message in history) <= 400
    await database.dispose()


def test_a_user_message_is_never_dropped_for_being_the_only_one() -> None:
    # The last message always survives, even when it alone is over the budget.
    messages = [
        Message(role="system", content="s"),
        Message(role="user", content="x" * 500),
    ]

    assert _trim_by_chars(messages, 100)[-1] is messages[-1]
