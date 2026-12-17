"""The API states, on every answer, what a browser may load, frame and run.

These tests hold the policy to the page and to the error answers, not only to a
happy one, because the header is added by the outermost middleware.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fastapi.testclient import TestClient
from support import AUTH, TOKEN, prepare_database

from core.config import Settings
from llm import FakeProvider
from skylar_api.main import create_app


def _client(tmp_path: Path, *, max_request_bytes: int | None = None) -> TestClient:
    settings = Settings(
        provider="fake",
        model="fake-1",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'skylar.db').as_posix()}",
        access_token=TOKEN,
        embedding_provider="hashing",
        **({"max_request_bytes": max_request_bytes} if max_request_bytes else {}),
    )
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("hi"))
    return TestClient(app)


def test_the_page_and_a_data_route_carry_the_policy(tmp_path: Path) -> None:
    client = _client(tmp_path)

    for response in (client.get("/"), client.get("/health", headers=AUTH)):
        assert response.status_code == 200
        policy = response.headers["content-security-policy"]
        assert "frame-ancestors 'none'" in policy
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["referrer-policy"] == "no-referrer"
        assert response.headers["x-frame-options"] == "DENY"


def test_a_refused_request_carries_the_policy_too(tmp_path: Path) -> None:
    """A 401 is still an answer; it must not be the one without the headers."""
    refused = _client(tmp_path).get("/api/messages")

    assert refused.status_code == 401
    assert refused.headers["content-security-policy"]
    assert refused.headers["x-content-type-options"] == "nosniff"


def test_an_oversized_body_carries_the_policy_too(tmp_path: Path) -> None:
    client = _client(tmp_path, max_request_bytes=1024)
    body = {"message": "x" * 2000}

    response = client.post("/api/chat", json=body, headers=AUTH)

    assert response.status_code == 413
    assert response.headers["content-security-policy"]
    assert response.headers["x-frame-options"] == "DENY"


def test_the_policy_allows_this_origin_only(tmp_path: Path) -> None:
    policy = _client(tmp_path).get("/").headers["content-security-policy"]

    assert policy.startswith("default-src 'self'")
    assert "http" not in policy
    assert "*" not in policy
    assert "'unsafe-eval'" not in policy
    assert "object-src 'none'" in policy
    assert "base-uri 'none'" in policy


def test_hsts_is_sent_only_when_tls_is_configured(tmp_path: Path) -> None:
    """Plain HTTP must not claim transport security it does not have."""
    plain = _client(tmp_path).get("/health", headers=AUTH)
    assert "strict-transport-security" not in plain.headers

    cert, key = tmp_path / "cert.pem", tmp_path / "key.pem"
    cert.write_text("cert")
    key.write_text("key")
    settings = Settings(
        provider="fake",
        model="fake-1",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'tls.db').as_posix()}",
        access_token=TOKEN,
        embedding_provider="hashing",
        tls_cert=cert,
        tls_key=key,
    )
    asyncio.run(prepare_database(settings.db_url))
    client = TestClient(create_app(settings, provider=FakeProvider("hi")))

    response = client.get("/health", headers=AUTH)
    assert response.headers["strict-transport-security"] == "max-age=31536000; includeSubDomains"


def test_the_hosted_docs_and_schema_are_not_served(tmp_path: Path) -> None:
    """/docs, /redoc and /openapi.json take no token, so this app serves none."""
    client = _client(tmp_path)

    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404, path
