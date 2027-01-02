"""Registry API routes: list and inspect configured modules."""

from __future__ import annotations

from contextlib import suppress
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Header, Request
from pydantic import BaseModel, ConfigDict, Field

from skylar_api import __version__
from skylar_api.errors import APIError
from skylar_api.modules.authorization import ModuleScopeDenied, authorize_module_scope
from skylar_api.modules.registry import (
    ModuleRegistry,
    contract_satisfied,
    load_registry,
)
from skylar_api.modules.router import ModuleCallError, ModuleUnavailableError

router = APIRouter(prefix="/api/modules", tags=["modules"])


class ModuleExecuteRequest(BaseModel):
    """One capability call to any registered module."""

    model_config = ConfigDict(extra="forbid")

    capability: str = Field(pattern=r"^[a-z][a-z0-9]*\.[a-z][a-z0-9]*$", max_length=80)
    input: dict[str, Any] = Field(default_factory=dict)
    mode: Literal["sync", "async"] = "sync"
    request_id: str | None = Field(default=None, min_length=1, max_length=100)
    context: dict[str, Any] | None = None


def _registry(request: Request) -> ModuleRegistry:
    value: ModuleRegistry = request.app.state.module_registry
    return value


def _require_enabled_module(request: Request, module_id: str) -> None:
    record = _registry(request).get(module_id)
    if record is None:
        raise APIError(404, "not_found", f"unknown module: {module_id}")
    if not record.enabled:
        raise APIError(503, "unavailable", f"module is disabled: {module_id}")


@router.get("")
async def list_modules(request: Request) -> dict[str, Any]:
    reg = _registry(request)
    items = []
    for m in reg.modules:
        items.append(
            {
                "id": m.id,
                "repo": m.repo,
                "version": m.version,
                "contract": m.contract,
                "enabled": m.enabled,
                "transport": m.transport,
                "base_url": m.base_url,
                "scopes": list(m.auth.scopes),
            }
        )
    return {"modules": items}


@router.post("/reload")
async def reload_registry(request: Request) -> dict[str, Any]:
    new_reg = load_registry()
    request.app.state.module_registry = new_reg
    router = request.app.state.module_router
    router.registry = new_reg
    request.app.state.module_health_poller.registry = new_reg
    scheduler = getattr(request.app.state, "module_scheduler", None)
    if scheduler is not None:
        scheduler.registry = new_reg
    return {"modules": [m.id for m in new_reg.modules]}


@router.get("/metrics")
async def module_metrics(request: Request) -> dict[str, Any]:
    r = request.app.state.module_router
    return {"metrics": r.metrics()}


@router.get("/capabilities")
async def capability_index(request: Request) -> dict[str, Any]:
    r = request.app.state.module_router
    index = await r.refresh_index()
    return {"index": index}


@router.get("/{module_id}")
async def get_module(module_id: str, request: Request) -> dict[str, Any]:
    reg = _registry(request)
    record = reg.get(module_id)
    if record is None:
        return {"error": "not_found", "module_id": module_id}
    return {
        "id": record.id,
        "repo": record.repo,
        "version": record.version,
        "contract": record.contract,
        "enabled": record.enabled,
        "transport": record.transport,
        "base_url": record.base_url,
        "scopes": list(record.auth.scopes),
        "compatible": contract_satisfied(record.contract, __version__),
        "limits": {
            "timeout_s": record.limits.timeout_s,
            "max_retries": record.limits.max_retries,
            "max_concurrent_tasks": record.limits.max_concurrent_tasks,
        },
    }


@router.get("/{module_id}/health")
async def module_health(module_id: str, request: Request) -> dict[str, Any]:
    poller = request.app.state.module_health_poller
    h = poller.status(module_id)
    reg = _registry(request)
    record = reg.get(module_id)
    compatible = None
    if record is not None:
        compatible = contract_satisfied(record.contract, __version__)
    return {
        "module_id": h.module_id,
        "status": h.status,
        "http_status": h.http_status,
        "detail": h.detail,
        "last_checked": h.last_checked,
        "compatible": compatible,
    }


@router.get("/{module_id}/capabilities")
async def module_capabilities(module_id: str, request: Request) -> dict[str, Any]:
    r = request.app.state.module_router
    try:
        data = await r.capabilities(module_id)
    except Exception as exc:
        return {"module_id": module_id, "error": str(exc), "capabilities": []}
    return {"module_id": module_id, "capabilities": data}


@router.post("/{module_id}/execute")
async def execute_module(
    request: Request,
    module_id: str,
    body: ModuleExecuteRequest,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> dict[str, Any]:
    """Call one capability on any enabled registry module through the generic router."""
    _require_enabled_module(request, module_id)
    reg = _registry(request)
    try:
        authorize_module_scope(reg, module_id, body.capability)
    except ModuleScopeDenied as error:
        with suppress(Exception):
            await request.app.state.db.add_audit_event(
                tool=f"module.{module_id}.authorization",
                state="denied",
                inputs_summary=body.capability[:120],
                decided_by="central",
            )
        raise APIError(403, "forbidden", str(error)) from error
    r: Any = request.app.state.module_router
    try:
        result: dict[str, Any] = await r.execute(
            module_id,
            body.capability,
            body.input,
            mode=body.mode,
            request_id=body.request_id,
            idempotency_key=idempotency_key,
            context=body.context,
        )
    except ModuleUnavailableError as exc:
        raise APIError(503, "unavailable", str(exc)) from exc
    except ModuleCallError as exc:
        raise APIError(502, "bad_gateway", str(exc)) from exc
    return result if isinstance(result, dict) else {"result": result}


@router.get("/{module_id}/status/{task_id}")
async def module_task_status(module_id: str, task_id: str, request: Request) -> dict[str, Any]:
    """Read one async task status from any registered module."""
    _require_enabled_module(request, module_id)
    r: Any = request.app.state.module_router
    try:
        result: dict[str, Any] = await r.task_status(module_id, task_id)
    except ModuleUnavailableError as exc:
        raise APIError(503, "unavailable", str(exc)) from exc
    except ModuleCallError as exc:
        raise APIError(502, "bad_gateway", str(exc)) from exc
    return result if isinstance(result, dict) else {"result": result}


@router.post("/{module_id}/cancel/{task_id}")
async def cancel_task(module_id: str, task_id: str, request: Request) -> dict[str, Any]:
    r: Any = request.app.state.module_router
    try:
        result = await r.cancel_task(module_id, task_id)
        typed: dict[str, Any] = result if isinstance(result, dict) else {}
        return typed
    except Exception as exc:
        return {"module_id": module_id, "error": str(exc)}


@router.get("/{module_id}/circuit")
async def circuit_state(module_id: str, request: Request) -> dict[str, Any]:
    r = request.app.state.module_router
    breaker = r.circuit(module_id)
    return {
        "module_id": module_id,
        "state": breaker.state.value,
        "failures": breaker.failures,
        "opened_at": breaker.opened_at,
    }
