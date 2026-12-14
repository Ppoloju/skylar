"""Shared test setup: settings that need no server, a database in a temp folder."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from core.config import Settings


@pytest.fixture
def settings_factory(tmp_path: Path) -> Callable[..., Settings]:
    """Build settings that point at a fresh SQLite file and need no server."""

    def make(**overrides: object) -> Settings:
        values: dict[str, object] = {
            "provider": "fake",
            "model": "fake-1",
            "database_url": f"sqlite+aiosqlite:///{(tmp_path / 'test.db').as_posix()}",
            "access_token": "test-token-0123456789abcdef0123",
            # Memory tests must not need Ollama: same interface, no network.
            "embedding_provider": "hashing",
            # High limits by default; the tests that check limits lower them.
            "rate_limit_per_minute": 1000,
            "chat_rate_limit_per_minute": 1000,
        }
        values.update(overrides)
        return Settings(**values)  # type: ignore[arg-type]

    return make
