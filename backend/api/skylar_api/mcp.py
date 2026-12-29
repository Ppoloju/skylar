"""Optional MCP (Model Context Protocol) integration.

Mounted only when SKYLAR_ENABLE_MCP=1. Off by default.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

router = APIRouter(prefix="/mcp", tags=["mcp"])


@router.get("/tools")
async def list_tools() -> dict[str, Any]:
    return {"tools": [], "enabled": True}


@router.post("/call")
async def call_tool(payload: dict[str, Any]) -> dict[str, Any]:
    return {"result": None, "error": "no tools registered", "echo": payload}
