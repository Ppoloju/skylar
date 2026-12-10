"""Phase 10.11: the coordinator's own route answers a held write, and Stop ends it.

The Agents view reads the board, the runs and the desk through the API, so these
tests use that API and not a coordinator called in isolation. A Notes run is
started over HTTP, waits on `create_file`, is approved from the page's own
endpoint, and then finishes — with its cost on the run row. The second test presses
the same Stop button the view draws while that call is still waiting.
"""

from __future__ import annotations

import asyncio
import json
import threading
import time
from collections.abc import AsyncIterator, Sequence
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from core.types import Message
from llm import LLMProvider
from llm.types import Completion, Usage
from research import PageFetcher
from skylar_api.main import create_app
from tools.builtin import default_tools
from tools.workspace import Workspace

# What one scripted completion reports: enough to prove the cost reaches the run.
PROMPT_TOKENS = 90
COMPLETION_TOKENS = 10
COST_PER_CALL = 0.0012


class ScriptedProvider(LLMProvider):
    """Answers from a script and reports tokens and money for each call."""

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
        return Completion(
            text=self.replies.pop(0),
            model="fake-1",
            provider="fake",
            usage=Usage(
                prompt_tokens=PROMPT_TOKENS,
                completion_tokens=COMPLETION_TOKENS,
                cost_usd=COST_PER_CALL,
            ),
        )

    async def stream(self, messages: Sequence[Message], **_: Any) -> AsyncIterator[str]:
        del messages
        while self.replies:
            yield self.replies.pop(0)


class SlowSecondCompletion(ScriptedProvider):
    """Proposes one read, pauses, then proposes another: Stop lands in the gap."""

    def __init__(self, path: str) -> None:
        super().__init__()
        self.path = path
        self.calls = 0
        self.second_started = threading.Event()

    async def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Completion:
        del messages, temperature, max_tokens
        self.calls += 1
        if self.calls > 1:
            self.second_started.set()
            # A slow model, not a blocked loop: other requests keep being served.
            await asyncio.sleep(1.0)
        return Completion(
            text=json.dumps({"tool": "read_file", "arguments": {"path": self.path}}),
            model="fake-1",
            provider="fake",
        )


def _proposal(path: str = "notes/tuesday.md") -> str:
    return json.dumps(
        {"tool": "create_file", "arguments": {"path": path, "content": "Buy milk.\n"}}
    )


def _workspace(tmp_path: Path) -> Workspace:
    root = tmp_path / "workspace"
    root.mkdir()
    return Workspace(root)


def _app(settings: Settings, provider: LLMProvider, tools: list[Any]) -> Any:
    import asyncio

    asyncio.run(prepare_database(settings.db_url))
    return create_app(settings, provider=provider, tools=tools)


def _start(client: TestClient, request: str) -> tuple[threading.Thread, dict[str, Any]]:
    """Send one coordinator request in a thread, the way a held run really waits."""
    result: dict[str, Any] = {}

    def call() -> None:
        result["response"] = client.post("/api/coordinator", json={"request": request})

    worker = threading.Thread(target=call, daemon=True)
    worker.start()
    return worker, result


def _wait_for_approval(client: TestClient, timeout_s: float = 5.0) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        approvals = client.get("/api/approvals").json()["approvals"]
        if approvals:
            return approvals[0]
        time.sleep(0.02)
    raise AssertionError("no approval arrived")


def _wait_for_running_run(client: TestClient, timeout_s: float = 5.0) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        runs = client.get("/api/runs").json()["runs"]
        if runs and runs[0]["status"] == "running":
            return runs[0]
        time.sleep(0.02)
    raise AssertionError("no running run arrived")


def test_a_notes_write_is_approved_from_the_page_and_finishes(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    workspace = _workspace(tmp_path)
    target = workspace.root / "notes" / "tuesday.md"
    provider = ScriptedProvider(_proposal(), '{"answer": "Wrote notes/tuesday.md."}')
    tools = default_tools(workspace, PageFetcher())
    # One portal for the held request and the page's requests: every call runs on
    # the same event loop, which is what a real server does (Phase 10.11).
    with TestClient(_app(settings, provider, tools), headers=AUTH) as client:
        worker, result = _start(client, "Write a note about the shopping")
        pending = _wait_for_approval(client)

        assert pending["tool"] == "create_file"
        assert not target.exists()

        approved = client.post(f"/api/approvals/{pending['id']}/approve")
        assert approved.status_code == 200

        worker.join(10)
        assert not worker.is_alive()
        response = result["response"]
        assert response.status_code == 200
        payload = response.json()["result"]
        assert payload["route"]["agent"] == "notes"
        assert payload["task"]["status"] == "done"
        assert payload["run"]["status"] == "completed"
        assert target.read_text(encoding="utf-8") == "Buy milk.\n"

        # The Agents view reads these rows: one completed run, holding no task,
        # with the cost both completions reported.
        runs = client.get("/api/runs").json()["runs"]
        assert runs[0]["status"] == "completed"
        assert runs[0]["agent"] == "notes"
        assert runs[0]["total_tokens"] == 2 * (PROMPT_TOKENS + COMPLETION_TOKENS)
        assert runs[0]["cost_usd"] == pytest.approx(2 * COST_PER_CALL)

        tasks = client.get("/api/tasks").json()["tasks"]
        assert tasks[0]["status"] == "done"
        assert tasks[0]["checked_out_by_run"] == ""
        assert tasks[0]["result_summary"] == "Wrote notes/tuesday.md."

        events = client.get("/api/audit", params={"limit": 50}).json()["events"]
        chain = [event["state"] for event in reversed(events) if event["tool"] == "create_file"]
        assert chain == ["suggested", "approved", "attempted", "completed"]


def test_stopping_between_two_steps_ends_the_run_before_the_second(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()
    workspace = _workspace(tmp_path)
    (workspace.root / "plan.md").write_text("Launch date: 3 March.\n", encoding="utf-8")
    provider = SlowSecondCompletion("plan.md")
    tools = default_tools(workspace, PageFetcher())
    with TestClient(_app(settings, provider, tools), headers=AUTH) as client:
        worker, result = _start(client, "Read the file plan.md")
        assert provider.second_started.wait(5)

        run = _wait_for_running_run(client)
        stopped = client.post(f"/api/runs/{run['id']}/stop")
        assert stopped.json()["stopped"] is True

        worker.join(10)
        assert not worker.is_alive()
        payload = result["response"].json()["result"]
        # The one read that already ran is kept; the second proposal never ran.
        assert payload["run"]["tools"] == {"read_file": 1}
        assert payload["run"]["status"] == "stopped"
        assert payload["task"]["status"] == "stopped"
        assert payload["answer"] == "The run was stopped before it answered."


def test_stopping_a_running_coordinator_run_ends_it_without_writing(
    settings_factory: Any, tmp_path: Path
) -> None:
    settings = settings_factory()  # the full approval lifetime: only Stop can end this
    workspace = _workspace(tmp_path)
    target = workspace.root / "notes" / "tuesday.md"
    provider = ScriptedProvider(_proposal())  # the run never reaches the answer
    tools = default_tools(workspace, PageFetcher())
    with TestClient(_app(settings, provider, tools), headers=AUTH) as client:
        worker, result = _start(client, "Write a note about the shopping")
        run = _wait_for_running_run(client)
        _wait_for_approval(client)

        # The button the view draws posts exactly this.
        stopped = client.post(f"/api/runs/{run['id']}/stop")
        assert stopped.status_code == 200
        assert stopped.json() == {"run_id": run["id"], "stopped": True}

        worker.join(10)
        assert not worker.is_alive()
        payload = result["response"].json()["result"]
        assert payload["task"]["status"] == "stopped"
        assert payload["run"]["status"] == "stopped"
        assert not target.exists()
        assert client.get("/api/approvals").json()["approvals"] == []

        # The refusal says who ended it: the person's stop, not the clock.
        events = client.get("/api/audit", params={"limit": 50}).json()["events"]
        assert any(
            event["tool"] == "create_file"
            and event["state"] == "denied"
            and event["decided_by"] == "stopped"
            for event in events
        )
