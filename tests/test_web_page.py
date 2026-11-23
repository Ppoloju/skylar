"""The page the browser gets, and the JSON it gets for a wrong API path.

Phase 5 serves the built React app from the same origin as the API, so these
two routes are the boundary between the page and the JSON routes.
"""

from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
from support import AUTH

from skylar_api.main import create_app


def test_the_page_is_public_and_has_no_data(settings_factory: Any) -> None:
    client = TestClient(create_app(settings_factory()))

    page = client.get("/")

    assert page.status_code == 200
    assert "text/html" in page.headers["content-type"]
    assert "<title>" in page.text.lower()


def test_an_unknown_api_path_stays_json_instead_of_becoming_the_page(
    settings_factory: Any,
) -> None:
    client = TestClient(create_app(settings_factory()), headers=AUTH)

    missing = client.get("/api/does-not-exist")

    assert missing.status_code == 404
    assert missing.headers["content-type"].startswith("application/json")
    assert missing.json()["error"]["code"] == "not_found"
