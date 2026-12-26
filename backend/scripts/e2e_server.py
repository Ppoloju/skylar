"""The backend the Playwright test talks to: fake model, temporary SQLite, no Ollama.

It listens on 127.0.0.1:8000 so the app's `/api` proxy reaches it, and uses the
same token the test puts in `sessionStorage`.
"""

from __future__ import annotations

import asyncio
import os
import tempfile
from collections.abc import AsyncIterator, Sequence
from pathlib import Path

import uvicorn

from core.config import Settings
from core.types import Message
from llm import FakeProvider
from skylar_api.db import Database
from skylar_api.main import create_app


class SlowFakeProvider(FakeProvider):
    """The same reply, one word every 150 ms, so a browser test can see a pose."""

    async def stream(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        async for chunk in super().stream(messages, temperature=temperature, max_tokens=max_tokens):
            await asyncio.sleep(0.15)
            yield chunk


def main() -> int:
    directory = Path(tempfile.mkdtemp(prefix="skylar-e2e-"))
    token = os.environ.get("SKYLAR_E2E_TOKEN", "e2e-token-0123456789abcdef01234567")
    port = int(os.environ.get("SKYLAR_E2E_PORT", "8000"))
    real_m12 = os.environ.get("SKYLAR_E2E_REAL_M12") == "1"
    real_llm = os.environ.get("SKYLAR_E2E_REAL_LLM") == "1"
    extra: dict[str, object] = {}
    if real_m12 or real_llm:
        extra["network_allowed"] = True
    if real_m12:
        extra.update(
            {
                "use_module_m12": True,
                "m12_base_url": os.environ.get("SKYLAR_E2E_M12_URL", "http://127.0.0.1:8823"),
                "m12_token": token,
            }
        )
    if real_llm:
        # The LLM adapter reads its switch, URL and token from the process environment.
        os.environ["USE_MODULE_LLM"] = "1"
        os.environ["SKYLAR_MODULE_LLM_URL"] = os.environ.get(
            "SKYLAR_E2E_LLM_URL", "http://127.0.0.1:8802"
        )
        os.environ["SKYLAR_MODULE_LLM_TOKEN"] = token
    settings = Settings(
        provider="fake",
        model="fake-1",
        access_token=token,
        database_url=f"sqlite+aiosqlite:///{(directory / 'e2e.db').as_posix()}",
        rate_limit_per_minute=1000,
        chat_rate_limit_per_minute=1000,
        **extra,  # type: ignore[arg-type]
    )

    async def prepare() -> None:
        database = Database(settings.db_url)
        await database.create_schema()
        await database.dispose()

    asyncio.run(prepare())
    uvicorn.run(
        create_app(settings, provider=SlowFakeProvider()),
        host="127.0.0.1",
        port=port,
        log_level="warning",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
