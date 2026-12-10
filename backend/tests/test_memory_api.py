"""Phase 7 over HTTP: the memory explorer, recall in chat, and the delete rule.

The 7.10 tests live here, at the level the user experiences them: a memory that
is deleted cannot come back in a prompt, a private scope never reaches chat, and
a shared write waits for review.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Sequence
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.types import Message
from llm import LLMProvider
from memory import Embedder, EmbeddingError
from skylar_api.main import create_app


class CapturingProvider(LLMProvider):
    """Keeps the prompts it was given, so a test can see what memory reached them."""

    name = "fake"

    def __init__(self) -> None:
        super().__init__("fake-1")
        self.prompts: list[list[Message]] = []

    async def complete(self, messages: Sequence[Message], **_: Any) -> Any:
        raise NotImplementedError

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        self.prompts.append(list(messages))
        yield "noted"


class DownEmbedder:
    """An embedding model that is down, so retrieval has words and nothing else."""

    name = "down"

    async def embed(self, texts: Sequence[str]) -> list[list[float]]:
        raise EmbeddingError("the embedding model is not running")


def _client(
    settings: Settings,
    provider: LLMProvider | None = None,
    embedder: Embedder | None = None,
) -> TestClient:
    asyncio.run(prepare_database(settings.db_url))
    return TestClient(
        create_app(settings, provider=provider or CapturingProvider(), embedder=embedder),
        headers=AUTH,
    )


def _events(body: str) -> list[dict[str, Any]]:
    return [
        json.loads(line[len("data: ") :]) for line in body.splitlines() if line.startswith("data: ")
    ]


def _prompt_text(provider: CapturingProvider, index: int = 0) -> str:
    return "\n".join(message.content for message in provider.prompts[index])


# --- the explorer -------------------------------------------------------------


def test_memories_can_be_created_listed_edited_and_deleted(settings_factory: Any) -> None:
    client = _client(settings_factory())

    created = client.post("/api/memories", json={"text": "the user prefers green tea"})
    assert created.status_code == 200
    memory = created.json()["memory"]
    assert memory["scope"] == "user"
    assert memory["status"] == "active"
    assert memory["untrusted"] is False
    assert "embedding" not in memory

    listed = client.get("/api/memories").json()
    assert listed["count"] == 1
    assert listed["memories"][0]["id"] == memory["id"]

    edited = client.put(f"/api/memories/{memory['id']}", json={"text": "the user prefers coffee"})
    assert edited.status_code == 200
    assert edited.json()["memory"]["text"] == "the user prefers coffee"

    assert client.delete(f"/api/memories/{memory['id']}").json() == {
        "deleted": True,
        "id": memory["id"],
    }
    assert client.get("/api/memories").json()["count"] == 0
    assert client.delete(f"/api/memories/{memory['id']}").status_code == 404


def test_a_shared_write_waits_for_review(settings_factory: Any) -> None:
    client = _client(settings_factory())

    proposed = client.post(
        "/api/memories", json={"text": "Project Orion ships in March", "scope": "shared"}
    ).json()["memory"]
    assert proposed["status"] == "proposed"

    pending = client.get("/api/memories", params={"status": "proposed"}).json()["memories"]
    assert [row["id"] for row in pending] == [proposed["id"]]
    # A proposal is not retrieved until it is accepted.
    assert client.get("/api/memories", params={"status": "active"}).json()["count"] == 0

    approved = client.post(f"/api/memories/{proposed['id']}/approve").json()["memory"]
    assert approved["status"] == "active"
    # Reviewing twice is refused: an approval is a decision, not a toggle.
    assert client.post(f"/api/memories/{proposed['id']}/reject").status_code == 404

    second = client.post("/api/memories", json={"text": "another claim", "scope": "shared"}).json()[
        "memory"
    ]
    rejected = client.post(f"/api/memories/{second['id']}/reject").json()["memory"]
    assert rejected["status"] == "archived"


def test_the_list_filters_by_scope_and_text_and_rejects_nonsense(settings_factory: Any) -> None:
    client = _client(settings_factory())
    client.post(
        "/api/memories", json={"text": "the astro project uses rust", "scope": "agent:research"}
    )
    client.post("/api/memories", json={"text": "the user drinks tea"})

    by_scope = client.get("/api/memories", params={"scope": "agent:research"}).json()
    assert [row["text"] for row in by_scope["memories"]] == ["the astro project uses rust"]

    found = client.get("/api/memories", params={"q": "ASTRO"}).json()
    assert [row["text"] for row in found["memories"]] == ["the astro project uses rust"]

    assert client.get("/api/memories", params={"scope": "agents:research"}).status_code == 400
    assert client.get("/api/memories", params={"status": "deleted"}).status_code == 400
    blank = client.post("/api/memories", json={"text": "   "})
    assert blank.status_code == 400


def test_export_returns_every_memory(settings_factory: Any) -> None:
    client = _client(settings_factory())
    client.post("/api/memories", json={"text": "one"})
    client.post("/api/memories", json={"text": "two", "scope": "shared"})

    exported = client.get("/api/memories/export").json()

    assert exported["count"] == 2
    assert {row["text"] for row in exported["memories"]} == {"one", "two"}


def test_a_deleted_memory_leaves_the_export_too(settings_factory: Any) -> None:
    client = _client(settings_factory())
    kept = client.post("/api/memories", json={"text": "the user prefers green tea"}).json()[
        "memory"
    ]
    removed = client.post("/api/memories", json={"text": "the office is in Bristol"}).json()[
        "memory"
    ]
    assert client.get("/api/memories/export").json()["count"] == 2

    assert client.delete(f"/api/memories/{removed['id']}").json()["deleted"] is True

    exported = client.get("/api/memories/export").json()
    assert exported["count"] == 1
    assert [row["id"] for row in exported["memories"]] == [kept["id"]]
    assert client.get("/api/memories", params={"q": "Bristol"}).json()["count"] == 0


def test_every_memory_route_needs_the_token(settings_factory: Any) -> None:
    settings = settings_factory()
    asyncio.run(prepare_database(settings.db_url))
    client = TestClient(create_app(settings, provider=CapturingProvider()))

    assert client.get("/api/memories").status_code == 401
    assert client.get("/api/memories/export").status_code == 401
    assert client.post("/api/memories", json={"text": "secret"}).status_code == 401
    assert client.delete("/api/memories/abc").status_code == 401


# --- chat ---------------------------------------------------------------------


def test_remember_that_saves_a_memory_and_says_so(settings_factory: Any) -> None:
    client = _client(settings_factory())

    body = client.post("/api/chat", json={"message": "Remember that my sister is called Ada."}).text
    events = _events(body)

    saved = [event for event in events if "memory_saved" in event]
    assert saved and saved[0]["memory_saved"]["text"] == "my sister is called Ada"
    assert any(event.get("done") for event in events)

    memories = client.get("/api/memories").json()["memories"]
    assert [(row["text"], row["source"]) for row in memories] == [
        ("my sister is called Ada", "user")
    ]


def test_chat_recalls_a_memory_and_records_which_one_answered(settings_factory: Any) -> None:
    provider = CapturingProvider()
    client = _client(settings_factory(), provider)
    client.post("/api/memories", json={"text": "the user prefers green tea"})

    body = client.post("/api/chat", json={"message": "what tea does the user prefer?"}).text
    events = _events(body)

    recalled = [event for event in events if "memories" in event]
    assert recalled and recalled[0]["memories"][0]["text"] == "the user prefers green tea"
    assert "green tea" in _prompt_text(provider)

    # The snapshot is stored with the answer, so history shows what it rested on.
    saved = client.get("/api/messages").json()["messages"][-1]
    assert [row["text"] for row in saved["memories_used"]] == ["the user prefers green tea"]


def test_a_stopword_only_question_recalls_nothing(settings_factory: Any) -> None:
    # "what is it" shares only grammar with this memory. With the model down there
    # is no meaning to fall back on, so nothing may reach the prompt.
    provider = CapturingProvider()
    client = _client(settings_factory(), provider, embedder=DownEmbedder())
    client.post("/api/memories", json={"text": "the user's laptop is a ThinkPad"})

    client.post("/api/chat", json={"message": "what is it?"})

    assert "ThinkPad" not in _prompt_text(provider, 0)
    assert client.get("/api/messages").json()["messages"][-1]["memories_used"] == []

    # A question with a subject still finds the same memory by its words alone.
    client.post("/api/chat", json={"message": "which laptop does the user have?"})
    assert "ThinkPad" in _prompt_text(provider, 1)


def test_a_deleted_memory_never_reaches_a_later_prompt(settings_factory: Any) -> None:
    provider = CapturingProvider()
    client = _client(settings_factory(), provider)
    memory = client.post("/api/memories", json={"text": "the user prefers green tea"}).json()[
        "memory"
    ]

    client.post("/api/chat", json={"message": "what tea does the user prefer?"})
    assert "green tea" in _prompt_text(provider, 0)

    client.delete(f"/api/memories/{memory['id']}")
    client.post("/api/chat", json={"message": "what tea does the user prefer?"})

    assert "green tea" not in _prompt_text(provider, 1)
    assert client.get("/api/messages").json()["messages"][-1]["memories_used"] == []


def test_private_scopes_stay_out_of_chat(settings_factory: Any) -> None:
    provider = CapturingProvider()
    client = _client(settings_factory(), provider)
    client.post(
        "/api/memories",
        json={"text": "the user prefers green tea", "scope": "agent:research"},
    )
    client.post(
        "/api/memories",
        json={"text": "the user prefers green tea", "scope": "task:task-1"},
    )

    client.post("/api/chat", json={"message": "what tea does the user prefer?"})

    assert "green tea" not in _prompt_text(provider)


def test_an_edited_memory_is_recalled_by_its_new_text(settings_factory: Any) -> None:
    provider = CapturingProvider()
    client = _client(settings_factory(), provider)
    memory = client.post("/api/memories", json={"text": "the user prefers green tea"}).json()[
        "memory"
    ]
    client.put(f"/api/memories/{memory['id']}", json={"text": "the user prefers black coffee"})

    client.post("/api/chat", json={"message": "what coffee does the user prefer?"})

    prompt = _prompt_text(provider)
    assert "black coffee" in prompt
    assert "green tea" not in prompt


def test_memory_can_be_switched_off(settings_factory: Any) -> None:
    provider = CapturingProvider()
    client = _client(settings_factory(memory_enabled=False), provider)
    client.post("/api/memories", json={"text": "the user prefers green tea"})

    body = client.post(
        "/api/chat", json={"message": "Remember that the user prefers green tea."}
    ).text

    assert not [event for event in _events(body) if "memory_saved" in event]
    # The user's own sentence is still in the prompt; only the memory block is gone.
    assert "Saved memory" not in _prompt_text(provider)
    assert client.get("/api/memories").json()["count"] == 1


def test_a_stopped_answer_still_records_the_memories_it_used(settings_factory: Any) -> None:
    provider = CapturingProvider()
    client = _client(settings_factory(chat_rate_limit_per_minute=1000), provider)
    client.post("/api/memories", json={"text": "the user prefers green tea"})

    client.post("/api/chat", json={"message": "what tea does the user prefer?"})

    saved = client.get("/api/messages").json()["messages"]
    assert [row["role"] for row in saved] == ["user", "assistant"]
    assert saved[-1]["memories_used"][0]["scope"] == "user"
