"""Phase 2B.1: the walking skeleton, tested with the offline fake provider."""

from pathlib import Path

from fastapi.testclient import TestClient

from core.config import Settings
from llm import FakeProvider
from skylar_api.main import create_app


def _client(tmp_path: Path, *, token: str = "") -> TestClient:
    settings = Settings(
        provider="fake",
        model="fake-1",
        database_path=tmp_path / "skylar.db",
        access_token=token,
    )
    return TestClient(create_app(settings, provider=FakeProvider("Streamed reply from a fake.")))


def test_health_reports_the_provider(tmp_path: Path) -> None:
    response = _client(tmp_path).get("/health")

    assert response.json() == {"status": "ok", "provider": "fake", "model": "fake-1"}
    # Phase 3.2: every response carries the id that its log lines share.
    assert response.headers["x-request-id"]


def test_chat_streams_and_saves_both_messages(tmp_path: Path) -> None:
    client = _client(tmp_path)
    with client.stream("POST", "/api/chat", json={"message": "hello there"}) as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())

    assert "Streamed" in body
    assert '"done": true' in body

    saved = client.get("/api/messages").json()["messages"]
    assert [row["role"] for row in saved] == ["user", "assistant"]
    assert saved[0]["content"] == "hello there"
    assert saved[1]["content"].strip() == "Streamed reply from a fake."


def test_history_survives_a_restart(tmp_path: Path) -> None:
    with _client(tmp_path).stream("POST", "/api/chat", json={"message": "remember me"}) as response:
        assert response.status_code == 200
        assert "".join(response.iter_text())

    # A new app object on the same database file is what a restart looks like here.
    restarted = _client(tmp_path)
    saved = restarted.get("/api/messages").json()["messages"]
    assert next(row["content"] for row in saved) == "remember me"
    assert len(saved) == 2


def test_messages_are_filtered_by_conversation(tmp_path: Path) -> None:
    client = _client(tmp_path)
    client.post("/api/chat", json={"message": "first", "conversation_id": "one"})
    client.post("/api/chat", json={"message": "second", "conversation_id": "two"})

    one = client.get("/api/messages", params={"conversation_id": "one"}).json()["messages"]

    assert [row["content"].strip() for row in one] == ["first", "Streamed reply from a fake."]
    assert {row["conversation_id"] for row in one} == {"one"}


def test_empty_message_is_rejected(tmp_path: Path) -> None:
    response = _client(tmp_path).post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_token_is_required_when_configured(tmp_path: Path) -> None:
    client = _client(tmp_path, token="secret-token")
    assert client.get("/health").status_code == 401
    allowed = client.get("/health", headers={"Authorization": "Bearer secret-token"})
    assert allowed.status_code == 200


def test_page_loads_without_the_token_but_data_does_not(tmp_path: Path) -> None:
    # The browser cannot add a header while loading the page, so `/` must stay open;
    # every route that touches the database or the model must not.
    client = _client(tmp_path, token="secret-token")
    page = client.get("/")
    assert page.status_code == 200
    assert "SKYLAR" in page.text
    assert client.get("/api/messages").status_code == 401
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 401


def test_wrong_token_is_rejected(tmp_path: Path) -> None:
    client = _client(tmp_path, token="secret-token")
    response = client.get("/api/messages", headers={"Authorization": "Bearer nope"})
    assert response.status_code == 401
