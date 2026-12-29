"""Registry API routes: list and inspect configured modules."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from skylar_api import __version__
from skylar_api.modules.registry import (
    ModuleRegistry,
    contract_satisfied,
    load_registry,
)

router = APIRouter(prefix="/api/modules", tags=["modules"])


def _registry(request: Request) -> ModuleRegistry:
    value: ModuleRegistry = request.app.state.module_registry
    return value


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
