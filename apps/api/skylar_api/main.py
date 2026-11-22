"""The Phase 4 API: streaming chat, saved history, and a token on every route.

Compared with the walking skeleton, the messages now live in SQLAlchemy tables
(PostgreSQL in Docker, SQLite for local work), older turns are summarised instead
of silently dropped, every failure has one JSON shape, and the API refuses to
start without an access token unless that is turned off on purpose.

Stopping follows the contract in `idea/02-architecture.md`: a client disconnect
halts the stream, the text produced so far is saved once with `stopped` set, and
the run ends with `{"stopped": true}` rather than an error.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import platform
import secrets
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, Depends, FastAPI, Header, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from core.config import Settings
from core.errors import ConfigError
from core.logging import (
    configure_logging,
    current_request_id,
    register_secrets,
    reset_request_id,
    set_request_id,
)
from core.prompts import load_prompt
from core.types import Message
from llm import LLMProvider, Router, build_router
from skylar_api import __version__
from skylar_api.context import build_context
from skylar_api.db import Database
from skylar_api.errors import APIError, install_error_handlers
from skylar_api.limits import BodySizeLimit, RateLimiter

STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_CONVERSATION = "default"

log = logging.getLogger("skylar.api")

Next = Callable[[Request], Awaitable[Response]]


class ChatRequest(BaseModel):
    """One message from the page."""

    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str = Field(default=DEFAULT_CONVERSATION, max_length=64)


def _event(payload: dict[str, Any]) -> str:
    """Server-sent event, the format the browser reads with a stream reader."""
    return f"data: {json.dumps(payload)}\n\n"


def _month() -> str:
    """The billing month key, in UTC so a travelling laptop does not change it."""
    return datetime.now(UTC).strftime("%Y-%m")


async def save_answer(
    db: Database,
    conversation_id: str,
    parts: list[str],
    model: str,
    *,
    stopped: bool,
) -> int:
    """Write a reply even if the request that produced it is being cancelled.

    A closed tab cancels the streaming task. Without the shield, that cancellation
    can land inside the insert and lose the partial answer; with it, the write
    finishes on its own before the cancellation is re-raised.
    """
    return await asyncio.shield(
        db.add_message(conversation_id, "assistant", "".join(parts), model, stopped=stopped)
    )


def create_app(settings: Settings | None = None, provider: LLMProvider | None = None) -> FastAPI:
    """Build the app. Tests pass a `FakeProvider`; the real app reads the environment."""
    settings = settings or Settings.from_env()
    token = settings.access_token.get_secret_value()
    if not token and not settings.allow_unauthenticated:
        # 4.5: an assistant with local file and model access is not open by default.
        raise ConfigError(
            "no access token is set: add SKYLAR_ACCESS_TOKEN to .env, or set "
            "SKYLAR_ALLOW_UNAUTHENTICATED=1 to run an open API on purpose"
        )

    configure_logging()
    # A token that reaches a log message by accident is replaced before it is written.
    register_secrets(settings.secret_values())
    system_prompt = load_prompt("chat")
    db = Database(settings.db_url)
    # The router applies the timeout, retries, fallback and budget rules; tests can
    # still pass one provider directly.
    engine = provider or build_router(settings)
    model_name = settings.model or engine.model
    general_limit = RateLimiter(settings.rate_limit_per_minute)
    chat_limit = RateLimiter(settings.chat_rate_limit_per_minute)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # Spend is stored, so a restart does not hand the cloud a fresh budget.
        if isinstance(engine, Router):
            engine.set_spent(await db.month_spend(_month()))
        yield
        await db.dispose()

    app = FastAPI(title="SKYLAR API", version=__version__, lifespan=lifespan)
    install_error_handlers(app)
    # Added innermost first: CORS wraps the size check, so even a 413 can be read
    # by the allowed front-end origin.
    app.add_middleware(BodySizeLimit, max_bytes=settings.max_request_bytes)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
        allow_credentials=False,
    )

    def require_token(authorization: Annotated[str | None, Header()] = None) -> None:
        """Every data route checks the token."""
        if not token:
            return
        expected = f"Bearer {token}"
        # Constant-time compare, so the token cannot be guessed a character at a time.
        if authorization is None or not secrets.compare_digest(authorization, expected):
            raise APIError(401, "unauthorized", "invalid or missing token")

    app.state.settings = settings
    app.state.db = db
    app.state.provider = engine

    @app.middleware("http")
    async def with_request_id(request: Request, call_next: Next) -> Response:
        """Give every log line in this request the same id, and time the request."""
        request_token = set_request_id()
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            log.exception(
                "request failed",
                extra={"method": request.method, "path": request.url.path},
            )
            raise
        else:
            response.headers["X-Request-ID"] = current_request_id()
            log.info(
                "request",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "ms": round((time.perf_counter() - started) * 1000, 1),
                },
            )
            return response
        finally:
            reset_request_id(request_token)

    # Every route that returns data goes on this router, so it cannot forget the
    # token or the general rate limit. The page itself stays public: it holds no
    # data, and a browser cannot send a header while it is loading the page.
    api = APIRouter(dependencies=[Depends(require_token), Depends(general_limit)])

    @api.get("/health")
    def health() -> dict[str, str]:
        """Is the API up, and which model would answer?"""
        return {"status": "ok", "provider": engine.name, "model": model_name}

    @api.get("/version")
    def version() -> dict[str, str]:
        """Which build is running: version, commit (when the image knows it), Python."""
        return {
            "name": "skylar-api",
            "version": __version__,
            "build": os.environ.get("SKYLAR_BUILD_SHA", "dev"),
            "python": platform.python_version(),
        }

    @api.get("/api/messages")
    async def messages(
        conversation_id: Annotated[str, Query(max_length=64)] = DEFAULT_CONVERSATION,
    ) -> dict[str, list[dict[str, Any]]]:
        """One saved conversation, oldest first, so the page can rebuild itself."""
        return {"messages": await db.recent_message_dicts(conversation_id, limit=100)}

    @api.get("/api/conversations")
    async def conversations() -> dict[str, list[dict[str, Any]]]:
        """The threads that exist, newest activity first."""
        return {"conversations": await db.list_conversations()}

    @api.post("/api/chat", dependencies=[Depends(chat_limit)])
    @api.post("/chat", dependencies=[Depends(chat_limit)], include_in_schema=False)
    async def chat(request: ChatRequest, raw: Request) -> StreamingResponse:
        """Save the question, stream the answer, then save the answer.

        The history comes from `build_context`: a sliding window plus a summary of
        whatever has already fallen out of it.
        """
        conversation = request.conversation_id
        await db.add_message(conversation, "user", request.message)
        history: list[Message] = await build_context(
            db,
            engine,
            conversation,
            prompt=system_prompt,
            window=settings.context_window,
            max_chars=settings.context_max_chars,
        )
        run_id = uuid4().hex
        spent_before = getattr(engine, "spent_usd", 0.0)

        async def events() -> AsyncIterator[str]:
            parts: list[str] = []
            stopped = False
            saved = False
            stream = engine.stream(history)
            try:
                async for delta in stream:
                    # A closed tab is a stop, not a reason to keep burning CPU.
                    if await raw.is_disconnected():
                        stopped = True
                        break
                    parts.append(delta)
                    yield _event({"delta": delta})
                message_id = await save_answer(db, conversation, parts, model_name, stopped=stopped)
                saved = True
                if stopped:
                    log.info("chat stopped", extra={"run_id": run_id})
                    yield _event({"stopped": True, "message_id": message_id})
                else:
                    yield _event({"done": True, "message_id": message_id, "model": model_name})
            except asyncio.CancelledError:
                # The client went away and the whole request was cancelled. Save
                # what was produced, shielded, then let the cancellation through.
                if not saved and parts:
                    await save_answer(db, conversation, parts, model_name, stopped=True)
                raise
            except Exception as error:  # reported to the page; the run must not hang
                log.exception("chat failed", extra={"provider": engine.name})
                detail = f"{type(error).__name__}: {error}"
                if not saved and parts:
                    await save_answer(db, conversation, parts, model_name, stopped=False)
                    saved = True
                yield _event({"error": detail})
            finally:
                # Closing the generator cancels the provider call behind it.
                close = getattr(stream, "aclose", None)
                if close is not None:
                    await close()
                # Phase 3 kept spend in memory; now a restart cannot reset the budget.
                spent_after = getattr(engine, "spent_usd", 0.0)
                if spent_after > spent_before:
                    await asyncio.shield(db.add_spend(spent_after - spent_before, _month()))

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    app.include_router(api)

    @app.get("/")
    def index() -> FileResponse:
        """The one page this skeleton has. Public, so the token prompt can appear."""
        return FileResponse(STATIC_DIR / "index.html")

    return app
