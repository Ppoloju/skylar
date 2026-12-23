"""Shared test setup: settings that need no server, a database in a temp folder."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from core.config import Settings


@pytest.fixture
def settings_factory(tmp_path: Path) -> Callable[..., Settings]:
    """Build settings that point at a fresh SQLite file and need no server."""

    # Optional PostgreSQL parity run: set SKYLAR_TEST_DATABASE_URL (or DATABASE_URL)
    # to a PostgreSQL URL and every test that uses this factory hits that server.
    # `prepare_database` empties the schema first, so tests stay independent.
    parity = os.environ.get("SKYLAR_TEST_DATABASE_URL") or os.environ.get("DATABASE_URL", "")
    postgres_url = parity if parity.startswith("postgres") else ""

    sqlite_url = f"sqlite+aiosqlite:///{(tmp_path / 'test.db').as_posix()}"

    def make(**overrides: object) -> Settings:
        values: dict[str, object] = {
            "provider": "fake",
            "model": "fake-1",
            "database_url": postgres_url or sqlite_url,
            "access_token": "test-token-0123456789abcdef0123",
            # Memory tests must not need Ollama: same interface, no network.
            "embedding_provider": "hashing",
            "module_token_dir": str(tmp_path / "module-tokens"),
            "m12_data_dir": str(tmp_path / "m12-data"),
            "llm_data_dir": str(tmp_path / "llm-data"),
            # High limits by default; the tests that check limits lower them.
            "rate_limit_per_minute": 1000,
            "chat_rate_limit_per_minute": 1000,
        }
        values.update(overrides)
        return Settings(**values)  # type: ignore[arg-type]

    return make


@pytest.fixture(autouse=True)
def _no_pool_for_postgres_parity(monkeypatch: pytest.MonkeyPatch) -> None:
    """On PostgreSQL parity runs, open one connection per operation.

    TestClient starts a fresh event loop for each request when it is not used as
    a context manager. A pooled asyncpg connection cannot move between loops, so
    the test engine uses NullPool; the app in production keeps its pool.
    """
    parity = os.environ.get("SKYLAR_TEST_DATABASE_URL") or os.environ.get("DATABASE_URL", "")
    if not parity.startswith("postgres"):
        return
    import support
    from sqlalchemy.pool import NullPool

    import skylar_api.db as db_module

    support.reset_prepared()

    real = db_module.create_async_engine

    def engine(url: str, **kwargs: object) -> object:
        kwargs["poolclass"] = NullPool
        return real(url, **kwargs)

    monkeypatch.setattr(db_module, "create_async_engine", engine)
