"""Helpers shared by the tests: one token, a temporary database, and the fakes.

Kept out of `conftest.py` because importing that module directly is discouraged;
pytest puts this folder on the path for test modules.
"""

from __future__ import annotations

from collections.abc import Sequence

from core.errors import ProviderError
from core.types import Message
from llm.types import Completion
from research.search import SearchResult
from skylar_api.db import Database

# Long enough to pass the setting's minimum length, like a real token.
TOKEN = "test-token-0123456789abcdef0123"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


# PostgreSQL URLs this test has already emptied; reset before every test by conftest.
_prepared: set[str] = set()


def reset_prepared() -> None:
    _prepared.clear()


async def prepare_database(url: str) -> None:
    """Create the tables on their own engine, then close it.

    The app gets a fresh engine, so no connection is tied to a test's event loop.
    Sync tests wrap this in `asyncio.run`. A shared PostgreSQL test server is
    emptied on the first call in a test, so tests stay independent, while a
    second call in the same test (a simulated restart) keeps the rows.
    """
    from skylar_api.models import Base

    database = Database(url)
    if url.startswith("postgres") and url not in _prepared:
        async with database.engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        _prepared.add(url)
    await database.create_schema()
    await database.dispose()


class FakeSearch:
    """A search engine that answers from a list and remembers what it was asked.

    `calls` keeps the query and the limit, because the pipeline's limits are part
    of what a test may need to pin; `queries` is only the words.
    """

    name = "fake-search"

    def __init__(
        self, results: Sequence[SearchResult] = (), *, fail_on: Sequence[str] = ()
    ) -> None:
        self.calls: list[tuple[str, int]] = []
        self._results = list(results)
        self._fail_on = set(fail_on)

    @property
    def queries(self) -> list[str]:
        return [query for query, _ in self.calls]

    async def search(self, query: str, *, limit: int = 5) -> list[SearchResult]:
        self.calls.append((query, limit))
        if query in self._fail_on:
            raise ProviderError("the engine is down", provider=self.name)
        return self._results[:limit]


class ScriptedModel:
    """A model that answers from a script and keeps every request it was given.

    `kwargs` records what else the caller passed, so a test can show that no
    tool schema rides along with a completion.
    """

    model = "scripted-1"

    def __init__(self, *replies: str) -> None:
        self.replies = list(replies)
        self.requests: list[list[Message]] = []
        self.kwargs: list[dict[str, object]] = []

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        self.requests.append(list(messages))
        self.kwargs.append({"temperature": temperature, "max_tokens": max_tokens})
        return Completion(
            text=self.replies.pop(0) if self.replies else "",
            model=self.model,
            provider="scripted",
        )
