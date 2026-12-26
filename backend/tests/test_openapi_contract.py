"""The checked-in web API schema and types match the live app."""

from __future__ import annotations

import json
from pathlib import Path

from core.config import Settings
from skylar_api.main import create_app

ROOT = Path(__file__).resolve().parents[2]


def test_checked_in_openapi_matches_live_app() -> None:
    settings = Settings(
        provider="fake",
        model="fake-1",
        access_token="export-only-0123456789abcdef",
        database_url="sqlite+aiosqlite:///:memory:",
    )
    schema = json.loads(json.dumps(create_app(settings).openapi()))
    checked_in = json.loads((ROOT / "frontend" / "openapi.json").read_text(encoding="utf-8"))
    assert checked_in == schema
    types = (ROOT / "frontend" / "src" / "api" / "schema.d.ts").read_text(encoding="utf-8")
    assert "/api/modules/m12/scan/stream" in types
    assert "/api/modules/llm/complete/stream" in types
