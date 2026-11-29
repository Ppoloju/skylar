"""One JSON shape for every failure, with no internal paths in the message.

The page (and later the React app) only has to understand one thing:

    {"error": {"code": "unauthorized", "message": "invalid or missing token",
               "request_id": "6f2..."}}

Unexpected exceptions are logged with their traceback and reported as a plain
"internal server error". A model failure keeps its own code and HTTP status so
the UI can offer "try again" instead of "something broke".
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from core.errors import ConfigError, ProviderError, SkylarError
from core.logging import current_request_id

__all__ = ["APIError", "error_body", "install_error_handlers"]

log = logging.getLogger("skylar.api.errors")

# Status codes get a stable, readable code so a client never parses prose.
_STATUS_CODES: dict[int, str] = {
    400: "invalid_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "too_large",
    415: "unsupported_media_type",
    422: "invalid_request",
    429: "rate_limited",
    500: "internal_error",
    502: "bad_gateway",
    503: "unavailable",
}


class APIError(Exception):
    """A failure the API raises on purpose, with the status and code it deserves."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        *,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.headers = dict(headers or {})


def error_body(code: str, message: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "request_id": current_request_id()}}


def _response(
    status_code: int, code: str, message: str, *, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    return JSONResponse(status_code=status_code, content=error_body(code, message), headers=headers)


def install_error_handlers(app: FastAPI) -> None:
    """Register every handler on the app, once."""

    @app.exception_handler(APIError)
    async def _api_error(_: Request, error: APIError) -> JSONResponse:
        return _response(error.status_code, error.code, error.message, headers=error.headers)

    @app.exception_handler(RequestValidationError)
    async def _invalid_body(_: Request, error: RequestValidationError) -> JSONResponse:
        # Only the field and the rule: never the offending value, which may be a token.
        parts = []
        for problem in error.errors()[:3]:
            location = ".".join(str(part) for part in problem["loc"] if part != "body")
            parts.append(f"{location}: {problem['msg']}" if location else str(problem["msg"]))
        return _response(400, "invalid_request", "; ".join(parts) or "invalid request body")

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_: Request, error: StarletteHTTPException) -> JSONResponse:
        code = _STATUS_CODES.get(error.status_code, "http_error")
        message = str(error.detail) if error.detail else code
        return _response(error.status_code, code, message, headers=error.headers)

    @app.exception_handler(ProviderError)
    async def _provider_error(_: Request, error: ProviderError) -> JSONResponse:
        log.warning("model provider failed", extra={"provider": error.provider})
        return _response(503, "provider_unavailable", str(error))

    @app.exception_handler(ConfigError)
    async def _config_error(_: Request, error: ConfigError) -> JSONResponse:
        # The detailed message names variables and paths, so it belongs in the log only.
        log.error("configuration error", extra={"detail": str(error)})
        return _response(500, "configuration_error", "the server is not configured correctly")

    @app.exception_handler(SkylarError)
    async def _skylar_error(_: Request, error: SkylarError) -> JSONResponse:
        return _response(400, "invalid_request", str(error))

    @app.exception_handler(Exception)
    async def _unexpected(_: Request, error: Exception) -> JSONResponse:
        log.exception("unhandled error", exc_info=error)
        return _response(500, "internal_error", "internal server error")
