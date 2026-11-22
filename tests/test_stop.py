"""The Stop contract: a cancelled stream still writes what it produced.

TestClient cannot close a response halfway through, so this exercises the piece
that would otherwise be lost: the shielded save. A slow insert makes the window
between "cancelled" and "written" wide enough to prove the shield matters.
"""

from __future__ import annotations

import asyncio
from contextlib import suppress
from typing import Any

from support import prepare_database

from skylar_api.db import Database
from skylar_api.main import save_answer


class SlowDatabase(Database):
    """Adds a pause before the insert, so a cancellation can land in the middle."""

    async def add_message(self, *args: Any, **kwargs: Any) -> int:
        await asyncio.sleep(0.05)
        return await super().add_message(*args, **kwargs)


async def test_a_cancelled_stream_still_saves_its_partial_answer(
    settings_factory: Any,
) -> None:
    settings = settings_factory()
    await prepare_database(settings.db_url)
    database = SlowDatabase(settings.db_url)
    await database.add_message("chat", "user", "tell me a story")

    task = asyncio.create_task(
        save_answer(database, "chat", ["Once upon ", "a time"], "fake-1", stopped=True)
    )
    await asyncio.sleep(0.01)
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task

    # The shielded write finishes on its own, without the cancelled task.
    await asyncio.sleep(0.15)

    rows = await database.recent_message_dicts("chat")
    assert rows[-1]["content"] == "Once upon a time"
    assert rows[-1]["stopped"] is True
    await database.dispose()
