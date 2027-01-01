"""Offline readiness check for SKYLAR.

Run: uv run python scripts/doctor.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


async def main() -> int:
    from core.config import Settings

    settings = Settings.from_env()
    ok = True

    def line(name: str, passed: bool, detail: str = "") -> None:
        nonlocal ok
        status = "PASS" if passed else "FAIL"
        if not passed:
            ok = False
        print(f"[{status}] {name}" + (f" - {detail}" if detail else ""))

    # Database
    try:
        from skylar_api.db import Database

        db = Database(settings.db_url)
        await db.dispose()
        line("database", True)
    except Exception as exc:
        line("database", False, str(exc))

    if not settings.network_allowed:
        line("ollama", True, "skipped (network disabled)")
        line("llm module", True, "skipped (network disabled)")
        line("m12 module", True, "skipped (network disabled)")
    else:
        # Ollama
        try:
            import httpx

            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(settings.ollama_url.rstrip("/") + "/api/tags")
            line("ollama", response.status_code == 200, f"HTTP {response.status_code}")
        except Exception as exc:
            line("ollama", False, str(exc))

        # E03 LLM module (optional)
        try:
            from skylar_api.adapters.llm import LLMAdapter

            llm_adapter = LLMAdapter(settings=settings)
            if llm_adapter.enabled:
                try:
                    health = await llm_adapter.health()
                    capabilities = await llm_adapter.capabilities()
                    contract = capabilities.get("contract", {})
                    major = contract.get("major") if isinstance(contract, dict) else None
                    version = health.get("version") if isinstance(health, dict) else None
                    line("llm module", True, f"version {version}, contract {major}")
                    line("llm capabilities", major == 1, f"contract major {major}")
                except Exception as exc:
                    line("llm module", False, str(exc))
            else:
                line("llm module", True, "disabled (optional)")
        except Exception as exc:
            line("llm module", False, str(exc))

        # M12 module (optional)
        try:
            from skylar_api.adapters.devpilot import M12Adapter

            adapter = M12Adapter(settings=settings)
            if adapter.enabled:
                try:
                    health = await adapter.health()
                    capabilities = await adapter.capabilities()
                    contract = capabilities.get("contract", {})
                    major = contract.get("major") if isinstance(contract, dict) else None
                    version = health.get("version") if isinstance(health, dict) else None
                    line("m12 module", True, f"version {version}, contract {major}")
                    line("m12 capabilities", major == 1, f"contract major {major}")
                except Exception as exc:
                    line("m12 module", False, str(exc))
            else:
                line("m12 module", True, "disabled (optional)")
        except Exception as exc:
            line("m12 module", False, str(exc))

    # Access token
    token = settings.access_token.get_secret_value()
    line("access token", bool(token), "set" if token else "missing")

    print()
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
