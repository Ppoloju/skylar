"""The walking skeleton: one page, one question, one streamed answer, one saved row.

This is deliberately small. It proves the whole path works: the page sends a
message, FastAPI passes it to a model, tokens stream back while they are made,
and both messages are stored so a restart does not lose them.

No tools, no memory, no research. Those arrive in later phases and build on this.
"""

from __future__ import annotations

import json
import secrets
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from skylar_api.providers import LLMProvider, build_provider
from skylar_api.settings import Settings
from skylar_api.store import MessageStore

STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_CONVERSATION = "default"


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
    store = MessageStore(settings.database_path)
    engine = provider or build_provider(settings.provider, settings.ollama_url, settings.model)
    model_name = settings.model or engine.name

    def require_token(authorization: Annotated[str | None, Header()] = None) -> None:
        """Every route checks the token. An unset token is allowed only for local dev."""
        if not settings.access_token:
            return
        expected = f"Bearer {settings.access_token}"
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
            {"role": row["role"], "content": row["content"]}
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
