"""Registry API routes: list and inspect configured modules."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from skylar_api.modules.registry import ModuleRegistry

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
        "limits": {
            "timeout_s": record.limits.timeout_s,
            "max_retries": record.limits.max_retries,
            "max_concurrent_tasks": record.limits.max_concurrent_tasks,
        },
    }


@router.get("/{module_id}/health")
async def module_health(module_id: str, request: Request) -> dict[str, Any]:
    poller = getattr(request.app.state, "module_health_poller", None)
    if poller is None:
        return {"module_id": module_id, "status": "unknown"}
    h = poller.status(module_id)
    return {
        "module_id": h.module_id,
        "status": h.status,
        "http_status": h.http_status,
        "detail": h.detail,
        "last_checked": h.last_checked,
    }


@router.get("/{module_id}/capabilities")
async def module_capabilities(module_id: str, request: Request) -> dict[str, Any]:
    r = getattr(request.app.state, "module_router", None)
    if r is None:
        return {"module_id": module_id, "capabilities": []}
    try:
        data = await r.capabilities(module_id)
    except Exception as exc:
        return {"module_id": module_id, "error": str(exc), "capabilities": []}
    return {"module_id": module_id, "capabilities": data}
