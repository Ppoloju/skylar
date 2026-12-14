"""Write the API's OpenAPI schema to `frontend/openapi.json`.

The web types are generated from this file, and CI fails when the checked-in
copy differs from the app. The app is built with throwaway settings so the
export needs no `.env`, no database connection and no token.
"""

from __future__ import annotations

import json
from pathlib import Path

from core.config import Settings
from skylar_api.main import create_app

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT.parent / "frontend" / "openapi.json"


def main() -> int:
    settings = Settings(
        provider="fake",
        model="fake-1",
        access_token="export-only-0123456789abcdef",
        database_url="sqlite+aiosqlite:///:memory:",
    )
    schema = create_app(settings).openapi()
    TARGET.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT.parent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
