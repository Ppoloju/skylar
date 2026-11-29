"""Helpers shared by the API tests: one token and a temporary database.

Kept out of `conftest.py` because importing that module directly is discouraged;
pytest puts this folder on the path for test modules.
"""

from __future__ import annotations

from skylar_api.db import Database

TOKEN = "test-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


async def prepare_database(url: str) -> None:
    """Create the tables on their own engine, then close it.

    The app gets a fresh engine, so no connection is tied to a test's event loop.
    Sync tests wrap this in `asyncio.run`.
    """
    database = Database(url)
    await database.create_schema()
    await database.dispose()
