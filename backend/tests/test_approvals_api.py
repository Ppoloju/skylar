"""Phase 9.4: an approval reaches the page, and the page's answer reaches the run.

The run that proposes a write holds its stream open while the call waits, so each
test starts it in a thread, answers through a second request, and then reads what
the run actually did. The unanswered case is the approval's own clock; the last
case is Stop, which must end a held wait at once instead of leaving it to expire.
"""

from __future__ import annotations

import asyncio
import json
import threading
import time
from collections.abc import AsyncIterator, Sequence
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.types import Message
from llm import LLMProvider
from llm.types import Completion
from skylar_agents.loop import RunStatus
from skylar_api.main import create_app
from tools.builtin import CreateFileTool
from tools.workspace import Workspace


class ScriptedProvider(LLMProvider):
    """Answers from a script: a tool proposal first, then the answer."""

    name = "fake"

    def __init__(self, *replies: str) -> None:
        super().__init__("fake-1")
        self.replies = list(replies)

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        del messages, temperature, max_tokens
        return Completion(text=self.replies.pop(0), model="fake-1", provider="fake")

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        del messages
        while self.replies:
            yield self.replies.pop(0)


def _proposal(path: str = "note.txt") -> str:
    """The loop's prose protocol: a JSON object naming one tool call."""
    return json.dumps({"tool": "create_file", "arguments": {"path": path, "content": "hi"}})


def _workspace(tmp_path: Path) -> Workspace:
    root = tmp_path / "workspace"
    root.mkdir()
    return Workspace(root)


def _app(settings: Settings, provider: LLMProvider, tools: list[Any]) -> Any:
    asyncio.run(prepare_database(settings.db_url))
    return create_app(settings, provider=provider, tools=tools)


def _start(
    client: TestClient, message: str = "write a note", *, mode: str = "assist"
) -> tuple[threading.Thread, dict[str, Any]]:
    """Run one agent turn in a thread and collect its server-sent events."""
    result: dict[str, Any] = {"events": []}

    def call() -> None:
        with client.stream(
            "POST", "/api/agent", json={"message": message, "mode": mode}
        ) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    result["events"].append(json.loads(line[len("data: ") :]))

    worker = threading.Thread(target=call, daemon=True)
    worker.start()
    return worker, result


def _first_event(result: dict[str, Any], key: str, timeout_s: float = 5.0) -> dict[str, Any]:
    """One event of a given kind, waiting for it to arrive."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        for event in result["events"]:
            if key in event:
                return event
        time.sleep(0.01)
    raise AssertionError(f"no {key!r} event arrived")


def _tool_events(client: TestClient, tool: str) -> list[dict[str, Any]]:
    """The stored audit events for one tool, oldest first."""
    events = client.get("/api/audit", params={"limit": 50}).json()["events"]
    return list(reversed([event for event in events if event["tool"] == tool]))


def _wait_for_approval(client: TestClient, timeout_s: float = 5.0) -> dict[str, Any]:
    """The panel's own request: the first call waiting for a person."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        approvals = client.get("/api/approvals").json()["approvals"]
        if approvals:
            return approvals[0]
        time.sleep(0.02)
    raise AssertionError("no approval arrived")


def test_approving_a_call_runs_it_and_finishes_the_run(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    workspace = _workspace(tmp_path)
    provider = ScriptedProvider(_proposal(), '{"answer": "wrote it"}')
    client = TestClient(_app(settings, provider, [CreateFileTool(workspace)]), headers=AUTH)

    worker, result = _start(client)
    pending = _wait_for_approval(client)

    assert pending["tool"] == "create_file"
    assert pending["risk"] == "write"
    assert pending["status"] == "pending"
    assert pending["expires_at"]
    assert "note.txt" in pending["summary"]
    # Nothing ran while the call was waiting.
    assert not (workspace.root / "note.txt").exists()

    approved = client.post(f"/api/approvals/{pending['id']}/approve")
    assert approved.status_code == 200
    assert approved.json()["approval"]["status"] == "approved"

    worker.join(10)
    assert not worker.is_alive()
    payload = _first_event(result, "agent")["agent"]
    assert payload["status"] == RunStatus.ANSWERED.value
    assert payload["answer"] == "wrote it"
    assert (workspace.root / "note.txt").read_text(encoding="utf-8") == "hi"
    assert client.get("/api/approvals").json()["approvals"] == []

    # A second answer is refused: the approval was already used.
    again = client.post(f"/api/approvals/{pending['id']}/approve")
    assert again.status_code == 409
    assert again.json()["error"]["code"] == "approval_not_pending"

    # The whole chain reaches the stored log the Activity view reads, in order:
    # Gate 9's approve half. A suggestion, a person's yes, an attempt, a finish.
    audited = _tool_events(client, "create_file")
    assert [event["state"] for event in audited] == [
        "suggested",
        "approved",
        "attempted",
        "completed",
    ]
    assert audited[1]["decided_by"] == "user"


def test_denying_a_call_runs_nothing_and_stops_the_run(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    workspace = _workspace(tmp_path)
    provider = ScriptedProvider(_proposal())  # the second reply is never needed
    client = TestClient(_app(settings, provider, [CreateFileTool(workspace)]), headers=AUTH)

    worker, result = _start(client)
    pending = _wait_for_approval(client)
    denied = client.post(f"/api/approvals/{pending['id']}/deny")

    assert denied.status_code == 200
    assert denied.json()["approval"]["status"] == "denied"
    worker.join(10)
    assert not worker.is_alive()
    assert _first_event(result, "agent")["agent"]["status"] == RunStatus.DENIED.value
    assert not (workspace.root / "note.txt").exists()

    saved = client.get("/api/messages").json()["messages"]
    assert saved[-1]["role"] == "assistant"
    assert "denied" in saved[-1]["content"]
    # Gate 9's deny half: suggested, then a person's no — and no attempt or
    # completion, because the tool never ran.
    audited = _tool_events(client, "create_file")
    assert [event["state"] for event in audited] == ["suggested", "denied"]
    assert audited[-1]["decided_by"] == "user"


def test_an_unanswered_approval_expires_as_denied(settings_factory: Any, tmp_path: Path) -> None:
    settings = settings_factory(tool_approval_ttl_s=0.75)
    workspace = _workspace(tmp_path)
    provider = ScriptedProvider(_proposal())
    client = TestClient(_app(settings, provider, [CreateFileTool(workspace)]), headers=AUTH)

    worker, result = _start(client)
    pending = _wait_for_approval(client)

    # Nobody answers: the run's own wait ends at the deadline.
    worker.join(10)
    assert not worker.is_alive()
    assert _first_event(result, "agent")["agent"]["status"] == RunStatus.DENIED.value
    assert not (workspace.root / "note.txt").exists()
    assert client.get("/api/approvals").json()["approvals"] == []

    # An answer that arrives late cannot revive it.
    late = client.post(f"/api/approvals/{pending['id']}/approve")
    assert late.status_code == 409
    assert late.json()["error"]["code"] == "approval_not_pending"

    events = client.get("/api/audit").json()["events"]
    assert any(event["state"] == "denied" and event["decided_by"] == "expiry" for event in events)


def test_stopping_a_held_run_denies_the_approval_at_once(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()  # the full five minutes, so only Stop can end it
    workspace = _workspace(tmp_path)
    provider = ScriptedProvider(_proposal())
    client = TestClient(_app(settings, provider, [CreateFileTool(workspace)]), headers=AUTH)

    worker, result = _start(client)
    pending = _wait_for_approval(client)
    run_id = _first_event(result, "run_id")["run_id"]

    stopped = client.post(f"/api/runs/{run_id}/stop")
    assert stopped.status_code == 200
    assert stopped.json() == {"run_id": run_id, "stopped": True}

    worker.join(10)
    assert not worker.is_alive()
    assert _first_event(result, "agent")["agent"]["status"] == RunStatus.DENIED.value
    assert any(event.get("stopped") is True for event in result["events"])
    assert not any(event.get("done") for event in result["events"])
    assert not (workspace.root / "note.txt").exists()
    assert client.get("/api/approvals").json()["approvals"] == []

    # The denial says why: a stop, not the clock and not the person.
    events = client.get("/api/audit").json()["events"]
    assert any(event["state"] == "denied" and event["decided_by"] == "stopped" for event in events)
    assert pending["tool"] == "create_file"


def test_ask_mode_answers_without_running_a_tool(settings_factory: Any, tmp_path: Path) -> None:
    settings = settings_factory()
    workspace = _workspace(tmp_path)
    provider = ScriptedProvider(_proposal(), '{"answer": "I would write note.txt."}')
    client = TestClient(_app(settings, provider, [CreateFileTool(workspace)]), headers=AUTH)

    worker, result = _start(client, mode="ask")
    worker.join(10)

    assert not worker.is_alive()
    payload = _first_event(result, "agent")["agent"]
    assert payload["status"] == RunStatus.ANSWERED.value
    assert payload["answer"] == "I would write note.txt."
    # Ask never acts: no file, no approval, and the proposal was an error the
    # model could read rather than a call the gate offered to a person.
    assert not (workspace.root / "note.txt").exists()
    assert client.get("/api/approvals").json()["approvals"] == []
    events = client.get("/api/audit").json()["events"]
    assert any(event["tool"] == "create_file" and event["state"] == "denied" for event in events)


def test_a_mode_that_does_not_exist_is_refused(settings_factory: Any, tmp_path: Path) -> None:
    client = TestClient(
        _app(settings_factory(), ScriptedProvider(), [CreateFileTool(_workspace(tmp_path))]),
        headers=AUTH,
    )

    refused = client.post("/api/agent", json={"message": "hi", "mode": "autonomous"})

    assert refused.status_code == 400
    assert refused.json()["error"]["code"] == "invalid_request"


def test_the_approval_routes_need_the_token_and_404_an_unknown_id(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    open_client = TestClient(
        _app(settings, ScriptedProvider(), [CreateFileTool(_workspace(tmp_path))])
    )
    assert open_client.get("/api/approvals").status_code == 401
    assert open_client.post("/api/approvals/anything/approve").status_code == 401
    assert open_client.post("/api/agent", json={"message": "hi"}).status_code == 401

    client = TestClient(create_app(settings, provider=ScriptedProvider()), headers=AUTH)
    assert client.post("/api/approvals/never-issued/approve").status_code == 404
    assert client.post("/api/approvals/never-issued/deny").status_code == 404
