"""Phase 2B.1, kept alive through Phase 4: page to API to streamed answer to disk."""

from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, TOKEN, prepare_database

from core.config import Settings
from core.errors import ConfigError
from llm import FakeProvider
from skylar_api.db import Database
from skylar_api.main import create_app


def _settings(tmp_path: Path, **overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "provider": "fake",
        "model": "fake-1",
        "database_url": f"sqlite+aiosqlite:///{(tmp_path / 'skylar.db').as_posix()}",
        "access_token": TOKEN,
        "embedding_provider": "hashing",
    }
    values.update(overrides)
    return Settings(**values)


def _client(tmp_path: Path) -> TestClient:
    settings = _settings(tmp_path)
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("Streamed reply from a fake."))
    return TestClient(app, headers=AUTH)


def test_health_reports_the_provider(tmp_path: Path) -> None:
    response = _client(tmp_path).get("/health")

    assert response.json() == {"status": "ok", "provider": "fake", "model": "fake-1"}
    assert response.headers["x-request-id"]


def test_stream_is_saved_and_survives_a_restart(tmp_path: Path) -> None:
    with _client(tmp_path).stream("POST", "/api/chat", json={"message": "remember me"}) as stream:
        assert "".join(stream.iter_text())

    # A new app object on the same database file is what a restart looks like here.
    restarted = _client(tmp_path)
    saved: list[dict[str, Any]] = restarted.get("/api/messages").json()["messages"]
    assert [row["content"].strip() for row in saved] == [
        "remember me",
        "Streamed reply from a fake.",
    ]


# Every GET route that returns stored or machine data. The page is public so a
# browser can load the form that asks for the token; these are not.
DATA_ROUTES = (
    "/api/messages",
    "/api/conversations",
    "/api/models",
    "/api/audit",
    "/api/approvals",
    "/api/tasks",
    "/api/runs",
    "/api/runs/limits",
    "/api/memories",
    "/api/memories/export",
    "/api/documents",
    "/api/export",
    "/api/settings",
    "/api/voice",
)


def test_the_page_loads_without_a_token_but_every_data_route_needs_one(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("hi"))
    client = TestClient(app)

    page = client.get("/")
    assert page.status_code == 200
    assert "SKYLAR" in page.text
    for path in DATA_ROUTES:
        assert client.get(path).status_code == 401, path
        assert client.get(path, headers=AUTH).status_code == 200, path


def _tasks_module() -> Any:
    path = Path(__file__).resolve().parents[1] / "scripts" / "tasks.py"
    spec = importlib.util.spec_from_file_location("skylar_tasks", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_api_listens_on_loopback_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """`tasks.py run` passes the validated bind host, loopback unless allowed."""
    monkeypatch.setenv("SKYLAR_BIND_HOST", "127.0.0.1")
    monkeypatch.delenv("SKYLAR_ALLOW_REMOTE", raising=False)
    monkeypatch.delenv("SKYLAR_REMOTE_ALLOWLIST", raising=False)
    module = _tasks_module()

    recorded: list[list[str]] = []
    module.run = lambda name, *args: bool(recorded.append([name, *args])) or True
    module.execute = lambda label, command, **kwargs: True
    assert module.serve() is True

    command = recorded[-1]
    assert command[:2] == ["uvicorn", "skylar_api.main:create_app"]
    host = command[command.index("--host") + 1]
    assert host == "127.0.0.1"


def test_the_api_refuses_a_public_interface_without_the_switch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Phase 12.2: a non-loopback host needs SKYLAR_ALLOW_REMOTE=1 and the allow-list."""
    monkeypatch.setenv("SKYLAR_BIND_HOST", "203.0.113.10")
    monkeypatch.delenv("SKYLAR_ALLOW_REMOTE", raising=False)
    monkeypatch.delenv("SKYLAR_REMOTE_ALLOWLIST", raising=False)
    with pytest.raises(ConfigError) as caught:
        Settings.from_env()
    assert "SKYLAR_ALLOW_REMOTE" in str(caught.value)

    # The app builder refuses even a settings object built without validation.
    bypassed = Settings.model_construct(bind_host="203.0.113.10", allow_remote=False)
    with pytest.raises(ConfigError) as caught_app:
        create_app(bypassed)
    assert "SKYLAR_ALLOW_REMOTE" in str(caught_app.value)

    # `tasks.py run` stops before it starts uvicorn.
    module = _tasks_module()
    recorded: list[list[str]] = []
    module.run = lambda name, *args: bool(recorded.append([name, *args])) or True
    module.execute = lambda label, command, **kwargs: True
    assert module.serve() is False
    assert recorded == []


def test_a_client_outside_the_allow_list_is_refused(tmp_path: Path) -> None:
    settings = _settings(
        tmp_path,
        bind_host="100.64.0.5",
        allow_remote=True,
        remote_allowlist=("100.64.0.0/10",),
    )
    asyncio.run(prepare_database(settings.db_url))
    app = create_app(settings, provider=FakeProvider("ok"))

    allowed = TestClient(app, headers=AUTH, client=("100.64.0.7", 50000))
    assert allowed.get("/health").status_code == 200

    refused = TestClient(app, headers=AUTH, client=("10.168.161.20", 50000))
    response = refused.get("/health")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden_client"

    loopback = TestClient(app, headers=AUTH, client=("127.0.0.1", 50000))
    assert loopback.get("/health").status_code == 200


def test_the_schema_file_is_a_sqlite_database(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    asyncio.run(prepare_database(settings.db_url))

    assert (tmp_path / "skylar.db").is_file()
    assert isinstance(settings.db_url, str)
    assert "sqlite+aiosqlite" in settings.db_url


def test_database_can_be_built_from_the_same_url(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    database = Database(settings.db_url)
    assert database.engine.url.drivername == "sqlite+aiosqlite"
