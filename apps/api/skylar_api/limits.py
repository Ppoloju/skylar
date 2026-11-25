"""Two cheap guards for a local API: a request size cap and a request rate cap.

Both are in-process and deliberately simple, because SKYLAR runs as one process
for one person. The rate limiter is a sliding window per client address and per
bucket; chat is stricter than reading history, because every chat call wakes the
model and that is what makes the laptop hot.

A second worker would need a shared counter, which is exactly why there is only
one worker.
"""

from __future__ import annotations

import json
import time
from collections import defaultdict, deque
from collections.abc import Callable, MutableMapping
from typing import Any

from fastapi import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from skylar_api.errors import APIError

__all__ = ["BodySizeLimit", "RateLimiter"]


class RateLimiter:
    """At most `limit` requests per client in `window_s` seconds.

    Used directly as a FastAPI dependency: constructing it once shares the
    counters, and calling it checks and counts the current request.
    """

    def __init__(
        self,
        limit: int,
        window_s: float = 60.0,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.limit = max(limit, 1)
        self.window_s = window_s
        self._clock = clock
        self._hits: MutableMapping[str, deque[float]] = defaultdict(deque)

    def retry_after(self, key: str) -> float:
        """Seconds to wait, or 0 when the request is allowed (and now counted)."""
        now = self._clock()
        hits = self._hits[key]
        while hits and now - hits[0] >= self.window_s:
            hits.popleft()
        if len(hits) >= self.limit:
            return max(self.window_s - (now - hits[0]), 0.0)
        hits.append(now)
        return 0.0

    def __call__(self, request: Request) -> None:
        client = request.client.host if request.client else "local"
        wait = self.retry_after(client)
        if wait > 0:
            seconds = max(1, int(wait + 0.999))
            raise APIError(
                429,
                "rate_limited",
                f"too many requests; try again in {seconds} second(s)",
                headers={"Retry-After": str(seconds)},
            )


class _BodyTooLarge(Exception):
    """Raised inside the wrapped `receive` to stop reading an oversized body."""


class BodySizeLimit:
    """Reject a body larger than its allowance with 413, before the model sees it.

    JSON bodies get `max_bytes`. A few routes carry a file instead, and each gets
    its own, larger allowance by path prefix, so a PDF upload does not quietly
    raise the limit for every other request.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        max_bytes: int,
        path_limits: dict[str, int] | None = None,
    ) -> None:
        self.app = app
        self.max_bytes = max_bytes
        self.path_limits = path_limits or {}

    def _allowance(self, path: str) -> int:
        return next(
            (limit for prefix, limit in self.path_limits.items() if path.startswith(prefix)),
            self.max_bytes,
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        allowance = self._allowance(scope.get("path", ""))
        headers = {key.lower(): value for key, value in scope.get("headers", [])}
        declared = headers.get(b"content-length", b"")
        if declared.isdigit() and int(declared) > allowance:
            await self._reject(send, allowance)
            return

        received = 0

        async def limited_receive() -> Message:
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > allowance:
                    raise _BodyTooLarge
            return message

        try:
            await self.app(scope, limited_receive, send)
        except _BodyTooLarge:
            await self._reject(send, allowance)

    async def _reject(self, send: Send, allowance: int) -> None:
        payload: dict[str, Any] = {
            "error": {
                "code": "too_large",
                "message": f"request body is larger than {allowance} bytes",
                "request_id": "-",
            }
        }
        body = json.dumps(payload).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 413,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})
