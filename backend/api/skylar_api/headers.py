"""Response headers that tell the browser what this page may load and frame.

The page needs nothing from another origin: its script, style, images and
requests all come from the API itself. So the content policy names this origin
only, refuses plugins, refuses framing by another page, and refuses a base tag or
a form that posts somewhere else. A browser that ignores one header still meets
the others, which is why several are sent.

`unsafe-inline` stays because the walking-skeleton page carries an inline script
and style block, and the React build writes inline style attributes. A nonce
would have to be put into a static file, so it would be the same value every
time and worth nothing.

The class is ASGI middleware that rewrites only the response start message, so it
costs one function call per request and adds no body copy.
"""

from __future__ import annotations

from starlette.types import ASGIApp, Message, Receive, Scope, Send

__all__ = ["SECURITY_HEADERS", "SecurityHeaders"]

# Same origin for everything; inline script and style because the pages use them;
# `blob:` media because a spoken reply is played from an object URL.
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "font-src 'self'; "
    "connect-src 'self'; "
    "media-src 'self' blob:; "
    "object-src 'none'; "
    "base-uri 'none'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)

SECURITY_HEADERS: tuple[tuple[str, str], ...] = (
    ("Content-Security-Policy", CONTENT_SECURITY_POLICY),
    # A browser must not guess a type and run an upload as a script.
    ("X-Content-Type-Options", "nosniff"),
    # The address of this page never leaves it, so no token in a query string leaks.
    ("Referrer-Policy", "no-referrer"),
    # Old browsers read this one; the frame rule above covers the rest.
    ("X-Frame-Options", "DENY"),
    ("Cross-Origin-Opener-Policy", "same-origin"),
    # The microphone serves the voice button; nothing else is offered.
    ("Permissions-Policy", "microphone=(self), camera=(), geolocation=()"),
)


class SecurityHeaders:
    """Add `SECURITY_HEADERS` to every HTTP response, whatever its status."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                message = {
                    **message,
                    "headers": [
                        *message.get("headers", []),
                        *[(name.encode(), value.encode()) for name, value in SECURITY_HEADERS],
                    ],
                }
            await send(message)

        await self.app(scope, receive, send_with_headers)
