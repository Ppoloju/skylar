"""Phase 12.4: per-device tokens with independent revoke and rate limit."""

from __future__ import annotations

import asyncio
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, TOKEN, prepare_database

from core.config import Settings
from llm import FakeProvider
from skylar_api.main import create_app


def _client(settings: Settings) -> TestClient:
    asyncio.run(prepare_database(settings.db_url))
    return TestClient(create_app(settings, provider=FakeProvider()))


async def _stored_hashes(url: str) -> list[str]:
    """The hashes as the database holds them, on SQLite or PostgreSQL."""
    from sqlalchemy import select

    from skylar_api.db import Database
    from skylar_api.models import DeviceTokenRow

    database = Database(url)
    try:
        async with database.sessions() as session:
            rows = (await session.scalars(select(DeviceTokenRow))).all()
            return [row.token_hash for row in rows]
    finally:
        await database.dispose()


def _pair(client: TestClient, name: str) -> tuple[str, str]:
    response = client.post("/api/devices/pair", json={"name": name}, headers=AUTH)
    assert response.status_code == 200, response.text
    body = response.json()
    return body["device"]["id"], body["token"]


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_pairing_returns_a_token_and_stores_only_its_hash(settings_factory: Any) -> None:
    settings = settings_factory()
    client = _client(settings)

    device_id, token = _pair(client, "phone")

    assert device_id
    assert token.startswith("skylar-device-")
    assert token != TOKEN
    stored = asyncio.run(_stored_hashes(settings.db_url))
    assert len(stored) == 1
    assert stored[0] != token
    assert len(stored[0]) == 64

    # The device token reaches the same data routes as the master token.
    assert client.get("/api/messages", headers=_bearer(token)).status_code == 200
    assert client.get("/health", headers=_bearer(token)).status_code == 200


def test_revoking_the_phone_token_returns_401_while_desktop_keeps_working(
    settings_factory: Any,
) -> None:
    client = _client(settings_factory())
    device_id, phone_token = _pair(client, "phone")
    other_id, other_token = _pair(client, "tablet")
    assert client.get("/health", headers=_bearer(phone_token)).status_code == 200

    revoked = client.delete(f"/api/devices/{device_id}", headers=AUTH)

    assert revoked.status_code == 200
    assert revoked.json() == {"revoked": True, "id": device_id}
    # The phone is out; the desktop master token and the other device still work.
    assert client.get("/api/messages", headers=_bearer(phone_token)).status_code == 401
    assert client.get("/health", headers=AUTH).status_code == 200
    assert client.get("/api/messages", headers=AUTH).status_code == 200
    assert client.get("/api/messages", headers=_bearer(other_token)).status_code == 200
    # A revoked device cannot be used again, and the list shows it as revoked.
    devices = {row["id"]: row for row in client.get("/api/devices", headers=AUTH).json()["devices"]}
    assert all("token" not in row and "token_hash" not in row for row in devices.values())
    assert devices[device_id]["active"] is False and devices[device_id]["revoked_at"]
    assert devices[other_id]["active"] is True
    # Revoking twice is harmless; an unknown id is a 404.
    assert client.delete(f"/api/devices/{device_id}", headers=AUTH).status_code == 200
    assert client.delete("/api/devices/never-issued", headers=AUTH).status_code == 404


def test_unknown_and_wrong_tokens_still_get_401(settings_factory: Any) -> None:
    client = _client(settings_factory())

    assert client.get("/health", headers=_bearer("skylar-device-wrong")).status_code == 401
    assert client.get("/health", headers=_bearer(TOKEN + "x")).status_code == 401
    assert client.get("/health", headers={"Authorization": "Basic abc"}).status_code == 401


def test_a_device_token_cannot_pair_list_or_revoke_devices(settings_factory: Any) -> None:
    client = _client(settings_factory())
    device_id, phone_token = _pair(client, "phone")
    _, other_token = _pair(client, "tablet")

    assert client.get("/api/devices", headers=_bearer(phone_token)).status_code == 403
    assert (
        client.post(
            "/api/devices/pair", json={"name": "third"}, headers=_bearer(phone_token)
        ).status_code
        == 403
    )
    assert (
        client.delete(f"/api/devices/{device_id}", headers=_bearer(other_token)).status_code == 403
    )
    assert client.get("/health", headers=_bearer(phone_token)).status_code == 200


def test_each_device_has_its_own_rate_limit(settings_factory: Any) -> None:
    client = _client(settings_factory(device_rate_limit_per_minute=1))
    _, phone_token = _pair(client, "phone")
    _, tablet_token = _pair(client, "tablet")

    assert client.get("/health", headers=_bearer(phone_token)).status_code == 200
    limited = client.get("/health", headers=_bearer(phone_token))
    assert limited.status_code == 429
    assert limited.json()["error"]["code"] == "rate_limited"
    assert int(limited.headers["retry-after"]) >= 1
    # The desktop master token and another device are unaffected.
    assert client.get("/health", headers=AUTH).status_code == 200
    assert client.get("/health", headers=_bearer(tablet_token)).status_code == 200


def test_pairing_needs_a_non_blank_name(settings_factory: Any) -> None:
    client = _client(settings_factory())

    assert client.post("/api/devices/pair", json={"name": "   "}, headers=AUTH).status_code == 400
    assert client.post("/api/devices/pair", json={}, headers=AUTH).status_code == 400
    assert client.get("/api/devices", headers=AUTH).json()["devices"] == []
