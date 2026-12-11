"""Phase 11.3: one export of everything, and one confirmed delete of everything.

The seed writes one row into each table the app owns — a conversation and its two
messages, a memory, a document with its chunk, a task and its run, one audit event
and one setting — then the API is asked for the export. Deleting needs the exact
word in the query string; afterwards every list is empty and the schema still
answers, which is what makes a second export possible.
"""

from __future__ import annotations

import asyncio
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from llm import FakeProvider
from memory import HashingEmbedder, MemoryService
from skylar_api.db import Database
from skylar_api.main import create_app

TABLES = (
    "conversations",
    "messages",
    "memories",
    "documents",
    "chunks",
    "tasks",
    "runs",
    "audit_events",
    "settings",
)


async def _seed(url: str) -> None:
    await prepare_database(url)
    database = Database(url)
    try:
        await database.add_message("default", "user", "hello from the export")
        await database.add_message("default", "assistant", "a reply", "fake-1")
        memories = MemoryService(database, HashingEmbedder())
        await memories.remember("Aurora ships in May.", scope="user")
        await database.insert_document(
            name="plan.pdf",
            kind="pdf",
            sha256="0" * 64,
            size=120,
            pages=1,
            chunks=[(1, "The launch is 3 March.", [0.5, 0.5])],
        )
        task = await database.create_task(
            title="A task", assigned_agent="notes", created_by="coordinator"
        )
        await database.create_run(agent="notes", task_id=task.id)
        await database.add_audit_event(tool="read_file", state="completed")
        await database.set_setting("model", "fake-1")
    finally:
        await database.dispose()


def _client(settings: Settings) -> TestClient:
    asyncio.run(_seed(settings.db_url))
    return TestClient(create_app(settings, provider=FakeProvider()), headers=AUTH)


def test_the_export_holds_every_table_and_no_vectors(settings_factory: Any) -> None:
    client = _client(settings_factory())

    response = client.get("/api/export")

    assert response.status_code == 200
    body = response.json()
    assert body["version"] == 1 and body["exported_at"]
    assert {row["id"] for row in body["conversations"]} == {"default"}
    assert {row["content"] for row in body["messages"]} == {
        "hello from the export",
        "a reply",
    }
    assert [row["text"] for row in body["memories"]] == ["Aurora ships in May."]
    assert [row["name"] for row in body["documents"]] == ["plan.pdf"]
    assert [row["text"] for row in body["chunks"]] == ["The launch is 3 March."]
    assert [row["title"] for row in body["tasks"]] == ["A task"]
    assert [row["agent"] for row in body["runs"]] == ["notes"]
    assert [row["tool"] for row in body["audit_events"]] == ["read_file"]
    assert [row["key"] for row in body["settings"]] == ["model"]
    # The embedding is storage, not data a person can use.
    assert "embedding" not in body["chunks"][0]


def test_delete_everything_needs_the_word_and_then_empties_each_table(
    settings_factory: Any,
) -> None:
    client = _client(settings_factory())

    refused = client.delete("/api/data")
    assert refused.status_code == 400
    assert refused.json()["error"]["code"] == "confirmation_required"
    assert len(client.get("/api/export").json()["messages"]) == 2

    response = client.delete("/api/data", params={"confirm": "delete-everything"})

    assert response.status_code == 200
    deleted = response.json()
    assert deleted["total"] == sum(deleted["deleted"].values()) > 0
    after = client.get("/api/export").json()
    for name in TABLES:
        assert after[name] == [], name
    # The ordinary routes read the same empty store, and the schema still answers.
    assert client.get("/api/memories").json()["count"] == 0
    assert client.get("/api/conversations").json()["conversations"] == []
    assert client.get("/api/export").status_code == 200
