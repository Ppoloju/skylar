"""Small central adapter for the E03 LLM module status routes.

It only reads health and capabilities. The module stays off unless
`USE_MODULE_LLM=1` and the network gate is on.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

import httpx

from core.config import Settings
from research.devpilot_adapter import ModuleDisabled, ModuleUnavailable

DEFAULT_URL = "http://127.0.0.1:8801"


class LLMAdapter:
    def __init__(
        self,
        *,
        settings: Settings | None = None,
        env: Mapping[str, str] | None = None,
        enabled: bool | None = None,
        base_url: str | None = None,
        token: str | None = None,
        timeout_s: float = 5.0,
        client: Any | None = None,
    ) -> None:
        source = env if env is not None else os.environ
        if enabled is None:
            raw = source.get("USE_MODULE_LLM", "0").strip().lower()
            enabled = raw in {"1", "true", "yes", "on"}
        network_allowed = (
            settings.network_allowed
            if settings is not None
            else (
                source.get("SKYLAR_NETWORK_ALLOWED", "0").strip().lower()
                in {"1", "true", "yes", "on"}
            )
        )
        self.enabled = bool(enabled) and network_allowed
        self.base_url = (base_url or source.get("SKYLAR_MODULE_LLM_URL") or DEFAULT_URL).rstrip("/")
        self.token = token if token is not None else source.get("SKYLAR_MODULE_LLM_TOKEN", "")
        self.timeout_s = timeout_s
        self.client = client

    async def _get(self, path: str) -> Any:
        if not self.enabled:
            raise ModuleDisabled("LLM adapter is disabled by feature flag")
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        owns_client = self.client is None
        client = (
            self.client if self.client is not None else httpx.AsyncClient(timeout=self.timeout_s)
        )
        try:
            response = await client.get(
                self.base_url + path, headers=headers, timeout=self.timeout_s
            )
        except Exception as exc:
            raise ModuleUnavailable(503, str(exc)) from exc
        finally:
            if owns_client and hasattr(client, "aclose"):
                await client.aclose()
        status = int(getattr(response, "status_code", 0))
        if status >= 400:
            try:
                detail = response.json()
            except Exception:
                detail = getattr(response, "text", "")
            raise ModuleUnavailable(status, detail)
        return response.json()

    async def health(self) -> Any:
        return await self._get("/health")

    async def capabilities(self) -> Any:
        return await self._get("/capabilities")


__all__ = ["LLMAdapter"]
