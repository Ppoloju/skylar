"""Reference module for contract v1.

This is not a SKYLAR module and never ships as one. It is the smallest FastAPI
service that satisfies the frozen contract, so the shared kit has something real
to run against. `fault="auth"` and `fault="error"` make it break the contract on
purpose, so the central test can prove the kit catches a bad module.
"""

from __future__ import annotations

import hmac
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

MODULE_NAME = "skylar-module-reference"
MODULE_VERSION = "0.1.0"
DEFAULT_TOKEN = "reference-module-token-0123456789"

_ALLOWED_REQUEST_FIELDS = {
    "request_id",
    "capability",
    "input",
    "mode",
    "timeout_s",
    "idempotency_key",
    "caller",
    "context",
}
_REQUIRED_REQUEST_FIELDS = {"request_id", "capability", "input", "mode"}
_TERMINAL = {"cancelled", "succeeded", "failed"}


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _capabilities_document() -> dict[str, Any]:
    return {
        "module": MODULE_NAME,
        "version": MODULE_VERSION,
        "contract": {"major": 1, "minor": 0},
        "description": "Reference module used to prove the contract kit",
        "standalone": True,
        "capabilities": [
            {
                "name": "reference.echo",
                "description": "Return the given text",
                "input_schema": {
                    "type": "object",
                    "required": ["text"],
                    "properties": {"text": {"type": "string"}},
                },
                "output_schema": {
                    "type": "object",
                    "required": ["text"],
                    "properties": {"text": {"type": "string"}},
                },
                "execution": "sync",
                "risk": "read",
                "permissions": ["reference.read"],
                "timeout_s": 10,
                "idempotent": True,
                "restart_safe": True,
            },
            {
                "name": "reference.job",
                "description": "Run a small asynchronous job",
                "input_schema": {
                    "type": "object",
                    "properties": {"steps": {"type": "integer"}},
                },
                "output_schema": {
                    "type": "object",
                    "properties": {"finished": {"type": "boolean"}},
                },
                "execution": "async",
                "risk": "read",
                "permissions": ["reference.run"],
                "timeout_s": 600,
                "idempotent": False,
                "restart_safe": False,
            },
            {
                "name": "reference.record",
                "description": "Record a small write result",
                "input_schema": {
                    "type": "object",
                    "required": ["note"],
                    "properties": {"note": {"type": "string"}},
                },
                "output_schema": {
                    "type": "object",
                    "properties": {"saved": {"type": "boolean"}},
                },
                "execution": "async",
                "risk": "write",
                "permissions": ["reference.write"],
                "timeout_s": 600,
                "idempotent": False,
                "restart_safe": False,
            },
        ],
        "auth": {"schemes": ["bearer"], "scoped_tokens": True},
        "resources": {
            "class": "lightweight_cpu",
            "cpu_cores": 1,
            "ram_mb": 64,
            "gpu": "none",
            "heavy": False,
            "estimated_seconds": 1,
        },
        "limits": {
            "max_request_bytes": 1048576,
            "max_concurrent_tasks": 1,
            "max_queue": 4,
        },
        "mcp": {"supported": False},
    }


def create_reference_app(*, token: str = DEFAULT_TOKEN, fault: str | None = None) -> FastAPI:
    """Build the reference app. fault: None, 'auth' or 'error'."""
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    tasks: dict[str, dict[str, Any]] = {}
    idempotency: dict[str, tuple[str, dict[str, Any]]] = {}

    def request_id(request: Request) -> str:
        return request.headers.get("x-request-id") or f"req_{uuid.uuid4().hex[:12]}"

    def error(
        status: int,
        code: str,
        message: str,
        rid: str,
        details: dict[str, Any] | None = None,
    ) -> JSONResponse:
        payload: dict[str, Any] = {"code": code, "message": message, "request_id": rid}
        if fault == "error":
            payload.pop("request_id")
        if details is not None:
            payload["details"] = details
        headers = {"Retry-After": "1"} if status in (429, 503) else {}
        return JSONResponse(
            {"error": payload}, status_code=status, headers={**headers, "X-Request-ID": rid}
        )

    def authorized(request: Request) -> bool:
        if fault == "auth":
            return True
        header = request.headers.get("authorization", "")
        if not header.startswith("Bearer "):
            return False
        return hmac.compare_digest(header[len("Bearer ") :], token)

    def status_body(task: dict[str, Any]) -> dict[str, Any]:
        return {
            "task_id": task["task_id"],
            "capability": task["capability"],
            "status": task["status"],
            "progress": task["progress"],
            "created_at": task["created_at"],
            "started_at": task["started_at"],
            "finished_at": task["finished_at"],
            "output": task["output"],
            "error": task["error"],
            "usage": task["usage"],
        }

    @app.get("/health")
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": MODULE_NAME,
            "version": MODULE_VERSION,
            "contract": "1.0",
            "mode": "standalone",
            "degraded": False,
            "dependencies": [],
            "time": _now(),
        }

    @app.get("/capabilities")
    async def capabilities(request: Request) -> JSONResponse:
        rid = request_id(request)
        if not authorized(request):
            return error(401, "unauthorized", "missing or invalid module token", rid)
        return JSONResponse(_capabilities_document(), headers={"X-Request-ID": rid})

    @app.post("/v1/execute")
    async def execute(request: Request) -> JSONResponse:
        rid = request_id(request)
        if not authorized(request):
            return error(401, "unauthorized", "missing or invalid module token", rid)
        try:
            body = await request.json()
        except Exception:
            return error(400, "invalid_request", "body must be JSON", rid)
        if not isinstance(body, dict):
            return error(400, "invalid_request", "body must be a JSON object", rid)

        unknown = sorted(set(body) - _ALLOWED_REQUEST_FIELDS)
        if unknown:
            return error(
                400,
                "invalid_request",
                f"unknown field: {unknown[0]}",
                rid,
                {"field": unknown[0]},
            )
        missing = sorted(_REQUIRED_REQUEST_FIELDS - set(body))
        if missing:
            return error(
                400,
                "invalid_request",
                f"missing field: {missing[0]}",
                rid,
                {"field": missing[0]},
            )

        capability = body["capability"]
        mode = body["mode"]
        fields = body["input"] if isinstance(body["input"], dict) else None
        if fields is None:
            return error(400, "invalid_request", "input must be an object", rid)

        if capability == "reference.echo":
            if mode != "sync":
                return error(400, "invalid_request", "reference.echo is sync only", rid)
            text = fields.get("text")
            if not isinstance(text, str) or not text.strip():
                return error(400, "invalid_request", "text must not be blank", rid)
            result = {
                "request_id": rid,
                "status": "succeeded",
                "capability": capability,
                "output": {"text": text},
                "usage": {
                    "tokens_in": 0,
                    "tokens_out": 0,
                    "cost_usd": 0.0,
                    "elapsed_ms": 2,
                },
                "warnings": [],
            }
            return JSONResponse(result, headers={"X-Request-ID": rid})

        if capability not in ("reference.job", "reference.record"):
            return error(404, "not_found", f"unknown capability: {capability}", rid)
        if mode != "async":
            return error(400, "invalid_request", f"{capability} is async only", rid)

        if capability == "reference.record":
            key = request.headers.get("idempotency-key") or body.get("idempotency_key")
            if not key:
                return error(
                    400,
                    "invalid_request",
                    "Idempotency-Key header is required for reference.record",
                    rid,
                )
            fingerprint = json.dumps(fields, sort_keys=True)
            if key in idempotency:
                old_fingerprint, old_response = idempotency[key]
                if old_fingerprint != fingerprint:
                    return error(
                        409,
                        "idempotency_conflict",
                        "idempotency key was already used with a different body",
                        rid,
                    )
                return JSONResponse(old_response, status_code=202, headers={"X-Request-ID": rid})

        task_id = f"tsk_{uuid.uuid4().hex[:12]}"
        steps = 2
        if capability == "reference.job":
            raw_steps = fields.get("steps", 2)
            if isinstance(raw_steps, int) and raw_steps > 0:
                steps = raw_steps
            state = "running"
            progress: dict[str, Any] | None = {"percent": 50, "message": "working"}
            output: dict[str, Any] | None = None
        else:
            state = "succeeded"
            progress = {"percent": 100}
            output = {"saved": True}

        task: dict[str, Any] = {
            "task_id": task_id,
            "capability": capability,
            "status": state,
            "remaining": steps,
            "created_at": _now(),
            "started_at": _now(),
            "finished_at": _now() if state == "succeeded" else None,
            "progress": progress,
            "output": output,
            "error": None,
            "usage": {
                "tokens_in": 0,
                "tokens_out": 0,
                "cost_usd": 0.0,
                "elapsed_ms": 0,
            },
        }
        tasks[task_id] = task
        response = {
            "request_id": rid,
            "status": "accepted",
            "task_id": task_id,
            "capability": capability,
            "status_url": f"/v1/status/{task_id}",
        }
        if capability == "reference.record":
            idempotency[str(key)] = (json.dumps(fields, sort_keys=True), response)
        return JSONResponse(response, status_code=202, headers={"X-Request-ID": rid})

    @app.get("/v1/status/{task_id}")
    async def status(task_id: str, request: Request) -> JSONResponse:
        rid = request_id(request)
        if not authorized(request):
            return error(401, "unauthorized", "missing or invalid module token", rid)
        task = tasks.get(task_id)
        if task is None:
            return error(404, "not_found", f"unknown task: {task_id}", rid)

        if task["status"] == "cancelling":
            task["status"] = "cancelled"
            task["finished_at"] = _now()
            task["progress"] = None
        elif task["status"] == "running":
            task["remaining"] -= 1
            if task["remaining"] <= 0:
                task["status"] = "succeeded"
                task["finished_at"] = _now()
                task["progress"] = {"percent": 100}
                task["output"] = {"finished": True}
        return JSONResponse(status_body(task), headers={"X-Request-ID": rid})

    @app.post("/v1/tasks/{task_id}/cancel")
    async def cancel(task_id: str, request: Request) -> JSONResponse:
        rid = request_id(request)
        if not authorized(request):
            return error(401, "unauthorized", "missing or invalid module token", rid)
        task = tasks.get(task_id)
        if task is None:
            return error(404, "not_found", f"unknown task: {task_id}", rid)
        if task["status"] in _TERMINAL:
            return JSONResponse(
                {"task_id": task_id, "status": task["status"]},
                status_code=200,
                headers={"X-Request-ID": rid},
            )
        task["status"] = "cancelling"
        return JSONResponse(
            {"task_id": task_id, "status": "cancelling"},
            status_code=202,
            headers={"X-Request-ID": rid},
        )

    return app
