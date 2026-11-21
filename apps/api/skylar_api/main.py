"""The walking skeleton: one page, one question, one streamed answer, one saved row.

This is deliberately small. It proves the whole path works: the page sends a
message, FastAPI passes it to a model, tokens stream back while they are made,
and both messages are stored so a restart does not lose them.

Settings, logging, errors, domain types and the provider interface now come from
the shared `core` and `llm` packages. No tools, no memory, no research yet.
"""

from __future__ import annotations

import json
import logging
import secrets
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from core.config import Settings
from core.logging import (
    configure_logging,
    current_request_id,
    register_secrets,
    reset_request_id,
    set_request_id,
)
from core.types import Message
from llm import LLMProvider, build_router
from skylar_api.store import MessageStore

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


def create_app(settings: Settings | None = None, provider: LLMProvider | None = None) -> FastAPI:
    """Build the app. Tests pass a `FakeProvider`; the real app reads the environment."""
    settings = settings or Settings.from_env()
    configure_logging()
    # A token that reaches a log message by accident is replaced before it is written.
    register_secrets(settings.secret_values())
    store = MessageStore(settings.database_path)
    # The router applies the timeout, retries, fallback and budget rules; tests can
    # still pass one provider directly.
    engine = provider or build_router(settings)
    model_name = settings.model or engine.model

    def require_token(authorization: Annotated[str | None, Header()] = None) -> None:
        """Every data route checks the token. An unset token is allowed only for local dev."""
        token = settings.access_token.get_secret_value()
        if not token:
            return
        expected = f"Bearer {token}"
        # Constant-time compare, so the token cannot be guessed a character at a time.
        if authorization is None or not secrets.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="invalid or missing token")

    app = FastAPI(title="SKYLAR API", version="0.0.1")
    # Every route that returns data goes on this router, so it cannot forget the
    # token. The page itself stays public: it holds no data, and a browser cannot
    # send a header while it is loading the page, so protecting it would leave the
    # token prompt unreachable.
    api = APIRouter(dependencies=[Depends(require_token)])
    app.state.settings = settings
    app.state.store = store
    app.state.provider = engine

    @app.middleware("http")
    async def with_request_id(request: Request, call_next: Next) -> Response:
        """Give every log line in this request the same id, and time the request."""
        token = set_request_id()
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
            reset_request_id(token)

    @api.get("/health")
    def health() -> dict[str, str]:
        """Is the API up, and which model would answer?"""
        return {"status": "ok", "provider": engine.name, "model": model_name}

    @api.get("/api/messages")
    def messages(
        conversation_id: Annotated[str, Query(max_length=64)] = DEFAULT_CONVERSATION,
    ) -> dict[str, list[dict[str, Any]]]:
        """One saved conversation, oldest first, so the page can rebuild itself."""
        return {"messages": store.recent(limit=100, conversation_id=conversation_id)}

    @api.post("/api/chat")
    async def chat(request: ChatRequest) -> StreamingResponse:
        """Save the question, stream the answer, then save the answer."""
        conversation = request.conversation_id
        store.add(conversation, "user", request.message)

        history = [
            Message(conversation_id=conversation, role=row["role"], content=row["content"])
            for row in store.recent(limit=20, conversation_id=conversation)
        ]

        async def events() -> AsyncIterator[str]:
            parts: list[str] = []
            try:
                async for delta in engine.stream(history):
                    parts.append(delta)
                    yield _event({"delta": delta})
                answer = "".join(parts)
                message_id = store.add(conversation, "assistant", answer, model_name)
                yield _event({"done": True, "message_id": message_id, "model": model_name})
            except Exception as error:  # reported to the page; the run must not hang
                log.exception("chat failed", extra={"provider": engine.name})
                detail = f"{type(error).__name__}: {error}"
                if parts:
                    store.add(conversation, "assistant", "".join(parts), model_name)
                yield _event({"error": detail})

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
