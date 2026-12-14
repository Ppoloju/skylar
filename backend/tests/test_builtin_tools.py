"""Phase 9.2: five tools that stay inside the workspace, and names they never read.

The interesting cases are the refusals: a path that climbs out, a link that
points out, and a secret that a person's approval must not be able to unlock.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

from core.config import Settings
from core.errors import PermissionDenied, ToolError
from core.types import ToolCall
from core.untrusted import UntrustedText
from tools.audit import InMemoryAuditLog
from tools.builtin import (
    CreateFileTool,
    ListDirectoryTool,
    OpenUrlTool,
    ReadFileTool,
    RunCommandTool,
    default_tools,
)
from tools.permissions import PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import AuditState, Decision, RiskLevel
from tools.workspace import Workspace, is_sensitive_path


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    root = tmp_path / "workspace"
    root.mkdir()
    return Workspace(root)


@pytest.fixture
def clean_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the developer's own `.env` out of a settings test."""
    monkeypatch.setattr("core.config.PROJECT_ROOT", tmp_path)


def _gate(*tools: Tool, policy: dict[RiskLevel, Decision] | None = None) -> PermissionGate:
    registry = ToolRegistry()
    registry.register_all(list(tools))
    return PermissionGate(registry, InMemoryAuditLog(), policy=policy)


class StubPage:
    """A fetched page, shaped like research's `Page` without needing a network."""

    def __init__(self, url: str, title: str, body: str) -> None:
        self.url = url
        self.title = title
        self.text = UntrustedText(body, source=url)


class StubFetcher:
    def __init__(self, page: StubPage | None = None) -> None:
        self.page = page or StubPage("https://example.com/a", "Example", "The page body.")
        self.asked: list[str] = []

    async def fetch(self, url: str, *, focus: Any = (), max_chars: int | None = None) -> StubPage:
        del focus, max_chars
        self.asked.append(url)
        return self.page


# --- the workspace policy ----------------------------------------------------


@pytest.mark.parametrize(
    "path",
    [
        "../outside.txt",
        "notes/../../outside.txt",
        "..\\outside.txt",
        "/etc/passwd",
        "C:\\Windows\\win.ini",
        "C:notes.txt",
    ],
)
async def test_a_path_outside_the_workspace_is_refused(workspace: Workspace, path: str) -> None:
    with pytest.raises(PermissionDenied):
        await ReadFileTool(workspace).run({"path": path})


def test_a_backslash_is_a_separator_on_every_host(workspace: Workspace) -> None:
    # On Linux a backslash is an ordinary character, so without this rule
    # `notes\\plan.md` would name a different file there than on Windows — and
    # `..\\outside.txt` would name an ordinary file rather than a climb-out.
    (workspace.root / "notes").mkdir()

    assert workspace.resolve("notes\\plan.md") == workspace.resolve("notes/plan.md")
    with pytest.raises(PermissionDenied):
        workspace.resolve("..\\outside.txt")


async def test_a_path_that_stays_inside_is_allowed(workspace: Workspace) -> None:
    (workspace.root / "notes").mkdir()
    (workspace.root / "notes" / "plan.md").write_text("inside", encoding="utf-8")

    output = await ReadFileTool(workspace).run({"path": "notes/../notes/plan.md"})

    assert "inside" in output


@pytest.mark.parametrize(
    "name",
    [".env", ".env.local", "deploy.pem", "server.key", "id_rsa", ".ssh/config", "certs/client.p12"],
)
def test_sensitive_names_are_recognised(name: str) -> None:
    assert is_sensitive_path(name)


@pytest.mark.parametrize("name", ["notes.txt", "src/app.py", "images/logo.png"])
def test_ordinary_names_are_not_sensitive(name: str) -> None:
    assert is_sensitive_path(name) == ""


async def test_a_sensitive_file_is_never_read(workspace: Workspace) -> None:
    (workspace.root / ".env").write_text("SKYLAR_ACCESS_TOKEN=super-secret", encoding="utf-8")

    with pytest.raises(PermissionDenied) as caught:
        await ReadFileTool(workspace).run({"path": ".env"})

    assert "sensitive" in str(caught.value)
    assert "super-secret" not in str(caught.value)


async def test_the_gate_never_offers_a_sensitive_read_for_approval(workspace: Workspace) -> None:
    tool = ReadFileTool(workspace)
    gate = _gate(tool, policy={RiskLevel.READ: Decision.ASK})

    with pytest.raises(PermissionDenied):
        gate.request_approval(ToolCall(tool="read_file", arguments={"path": ".env"}))

    assert gate.pending() == ()
    assert gate.audit.states("read_file") == (AuditState.DENIED,)
    assert gate.audit.events[-1].decided_by == "guard"


async def test_an_auto_approved_sensitive_read_is_still_refused(workspace: Workspace) -> None:
    (workspace.root / ".env").write_text("SKYLAR_ACCESS_TOKEN=super-secret", encoding="utf-8")
    tool = ReadFileTool(workspace)
    gate = _gate(tool)  # the default policy runs reads without a prompt

    with pytest.raises(PermissionDenied):
        await gate.execute(ToolCall(tool="read_file", arguments={"path": ".env"}))

    assert AuditState.COMPLETED not in gate.audit.states("read_file")


async def test_a_call_without_a_path_fails_validation_not_the_guard(workspace: Workspace) -> None:
    tool = ReadFileTool(workspace)
    gate = _gate(tool)

    result = await gate.execute(ToolCall(tool="read_file", arguments={}))

    assert result.ok is False
    assert "invalid argument" in result.error


async def test_a_link_that_points_out_is_refused(workspace: Workspace, tmp_path: Path) -> None:
    outside = tmp_path / "outside.txt"
    outside.write_text("not yours", encoding="utf-8")
    link = workspace.root / "link.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("this machine cannot create a symlink")

    with pytest.raises(PermissionDenied):
        await ReadFileTool(workspace).run({"path": "link.txt"})


# --- reading -----------------------------------------------------------------


async def test_read_file_returns_text_through_the_gate(workspace: Workspace) -> None:
    (workspace.root / "notes.txt").write_text("the meeting is at 4pm", encoding="utf-8")
    tool = ReadFileTool(workspace)
    gate = _gate(tool)

    result = await gate.execute(ToolCall(tool="read_file", arguments={"path": "notes.txt"}))

    assert result.ok is True
    assert "the meeting is at 4pm" in result.output
    assert gate.audit.states("read_file") == (
        AuditState.SUGGESTED,
        AuditState.ATTEMPTED,
        AuditState.COMPLETED,
    )


async def test_read_file_refuses_a_binary_file(workspace: Workspace) -> None:
    (workspace.root / "image.bin").write_bytes(b"\x00\x01\x02\x03")

    with pytest.raises(ToolError):
        await ReadFileTool(workspace).run({"path": "image.bin"})


async def test_read_file_names_a_missing_file(workspace: Workspace) -> None:
    with pytest.raises(ToolError):
        await ReadFileTool(workspace).run({"path": "missing.txt"})


async def test_list_directory_names_entries_and_hides_sensitive_names(
    workspace: Workspace,
) -> None:
    (workspace.root / "notes.txt").write_text("x", encoding="utf-8")
    (workspace.root / ".env").write_text("x", encoding="utf-8")
    (workspace.root / "sub").mkdir()

    output = await ListDirectoryTool(workspace).run({})

    assert "notes.txt" in output
    assert "sub/" in output
    assert ".env" not in output
    assert "1 sensitive name(s) not shown" in output


# --- writing -----------------------------------------------------------------


async def test_create_file_writes_inside_the_workspace(workspace: Workspace) -> None:
    output = await CreateFileTool(workspace).run({"path": "drafts/plan.md", "content": "hello"})

    assert (workspace.root / "drafts" / "plan.md").read_text(encoding="utf-8") == "hello"
    assert "wrote" in output


async def test_create_file_refuses_outside_and_sensitive_paths(
    workspace: Workspace, tmp_path: Path
) -> None:
    tool = CreateFileTool(workspace)

    with pytest.raises(PermissionDenied):
        await tool.run({"path": "../escape.txt", "content": "x"})
    with pytest.raises(PermissionDenied):
        await tool.run({"path": ".env", "content": "x"})

    assert not (tmp_path / "escape.txt").exists()
    assert not (workspace.root / ".env").exists()


async def test_a_write_waits_for_approval_and_then_writes(workspace: Workspace) -> None:
    tool = CreateFileTool(workspace)
    gate = _gate(tool)
    call = ToolCall(tool="create_file", arguments={"path": "note.txt", "content": "hi"})

    approval = gate.request_approval(call, run_id="run-1")
    assert not (workspace.root / "note.txt").exists()

    gate.approve(approval.id, run_id="run-1")
    result = await gate.execute(call, approval_id=approval.id, run_id="run-1")

    assert result.ok is True
    assert (workspace.root / "note.txt").read_text(encoding="utf-8") == "hi"
    assert gate.audit.states("create_file") == (
        AuditState.SUGGESTED,
        AuditState.APPROVED,
        AuditState.ATTEMPTED,
        AuditState.COMPLETED,
    )


# --- the network -------------------------------------------------------------


async def test_open_url_returns_the_page_under_one_fence() -> None:
    fetcher = StubFetcher()
    tool = OpenUrlTool(fetcher)

    output = await tool.run({"url": "https://example.com/a"})

    assert fetcher.asked == ["https://example.com/a"]
    # One fence carries the title, the address and the body; there is no second
    # fence and no escaped copy of this one.
    assert output.count("<untrusted ") == 1
    assert output.count("</untrusted>") == 1
    assert '<untrusted source="https://example.com/a">' in output
    assert "Example (https://example.com/a)" in output
    assert "The page body." in output
    assert tool.output_is_quoted is True


async def test_open_url_asks_a_person_first() -> None:
    fetcher = StubFetcher()
    tool = OpenUrlTool(fetcher)
    gate = _gate(tool)

    approval = gate.request_approval(
        ToolCall(tool="open_url", arguments={"url": "https://example.com/a"})
    )

    assert approval.risk is RiskLevel.EXTERNAL
    assert fetcher.asked == []


# --- commands ----------------------------------------------------------------


async def test_run_command_runs_an_allowed_program_in_the_workspace(
    workspace: Workspace,
) -> None:
    tool = RunCommandTool(workspace, allowed=[sys.executable])

    output = await tool.run({"argv": [sys.executable, "-c", "open('marker.txt', 'w').write('x')"]})

    assert "exited 0" in output
    assert (workspace.root / "marker.txt").read_text(encoding="utf-8") == "x"


async def test_run_command_does_not_use_a_shell(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=[sys.executable])

    output = await tool.run(
        {"argv": [sys.executable, "-c", "import sys; print(sys.argv[1])", "one && two"]}
    )

    assert "one && two" in output


async def test_run_command_does_not_pass_the_api_secrets(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SKYLAR_ACCESS_TOKEN", "super-secret")
    tool = RunCommandTool(workspace, allowed=[sys.executable])

    output = await tool.run(
        {
            "argv": [
                sys.executable,
                "-c",
                "import os; print('leak' if 'SKYLAR_ACCESS_TOKEN' in os.environ else 'clean')",
            ]
        }
    )

    assert "clean" in output
    assert "super-secret" not in output


async def test_run_command_refuses_a_program_that_is_not_listed(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=["git"])

    with pytest.raises(PermissionDenied):
        await tool.run({"argv": ["definitely-not-git", "--version"]})


async def test_the_gate_never_offers_an_unlisted_command(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=["git"])
    gate = _gate(tool)

    with pytest.raises(PermissionDenied):
        gate.request_approval(
            ToolCall(tool="run_command", arguments={"argv": ["definitely-not-git"]})
        )

    assert gate.pending() == ()
    assert gate.audit.events[-1].decided_by == "guard"


async def test_run_command_refuses_a_sensitive_argument(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=[sys.executable])

    with pytest.raises(PermissionDenied):
        await tool.run({"argv": [sys.executable, "-c", "print(open('x').read())", ".env"]})


async def test_run_command_times_out_and_says_for_how_long(
    workspace: Workspace,
) -> None:
    tool = RunCommandTool(workspace, allowed=[sys.executable], timeout_s=0.2)

    with pytest.raises(ToolError) as caught:
        await tool.run({"argv": [sys.executable, "-c", "import time; time.sleep(5)"]})

    assert "did not finish within 0.2s" in str(caught.value)


async def test_run_command_caps_its_output(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=[sys.executable], max_output_chars=50)

    output = await tool.run({"argv": [sys.executable, "-c", "print('x' * 500)"]})

    assert "truncated at 50 characters" in output
    assert len(output) < 300


async def test_run_command_caps_stderr_as_well_as_stdout(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=[sys.executable], max_output_chars=40)

    output = await tool.run(
        {"argv": [sys.executable, "-c", "import sys; sys.stderr.write('e' * 500)"]}
    )

    assert "stderr:" in output
    assert "truncated at 40 characters" in output


async def test_an_empty_allow_list_refuses_every_program(workspace: Workspace) -> None:
    tool = RunCommandTool(workspace, allowed=[])

    with pytest.raises(PermissionDenied) as caught:
        await tool.run({"argv": ["git", "--version"]})

    assert "allowed: none" in str(caught.value)


def test_a_shell_operator_in_the_program_name_is_not_an_allowed_program(
    workspace: Workspace,
) -> None:
    tool = RunCommandTool(workspace, allowed=["git"])

    # There is no shell: this is one program name, and it is not git.
    with pytest.raises(PermissionDenied):
        tool.guard({"argv": ["git; rm -rf /", "--version"]})


# --- resolving a program (task 18) -------------------------------------------


async def test_run_command_resolves_a_bare_name_to_a_path_outside_the_workspace(
    workspace: Workspace,
) -> None:
    import shutil

    found = shutil.which(sys.executable)
    assert found is not None
    bare = Path(found).stem
    tool = RunCommandTool(workspace, allowed=[bare])

    output = await tool.run({"argv": [bare, "-c", "print('resolved')"]})

    assert "resolved" in output


async def test_run_command_refuses_a_program_inside_the_workspace(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    import shutil

    # Put a fake `git` inside the workspace, where a read could plant one.
    planted = workspace.root / "git.exe"
    planted.write_text("not a program", encoding="utf-8")
    real_which = shutil.which

    def fake_which(name: str, path: str | None = None) -> str | None:
        if name in ("git", "git.exe"):
            return str(planted)
        return real_which(name, path=path)

    monkeypatch.setattr("shutil.which", fake_which)
    tool = RunCommandTool(workspace, allowed=["git"])

    with pytest.raises(PermissionDenied, match="inside the workspace"):
        await tool.run({"argv": ["git", "--version"]})


async def test_run_command_says_when_no_such_program_is_on_path(
    workspace: Workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda name, path=None: None)
    tool = RunCommandTool(workspace, allowed=[sys.executable])

    with pytest.raises(ToolError, match="no such program on PATH"):
        await tool.run({"argv": [sys.executable, "-c", "pass"]})


def test_the_allow_list_a_person_configured_is_what_the_tool_uses(
    workspace: Workspace, clean_env: None
) -> None:
    settings = Settings.from_env(env={"TOOL_COMMAND_ALLOWLIST": "git, uv"})
    tools = {
        tool.name: tool
        for tool in default_tools(
            workspace, StubFetcher(), allowed_commands=settings.tool_command_allowlist
        )
    }

    # The configured names pass the guard; the tool's old default does not.
    tools["run_command"].guard({"argv": ["uv", "--version"]})
    with pytest.raises(PermissionDenied) as caught:
        tools["run_command"].guard({"argv": ["python", "--version"]})

    assert "allowed: git, uv" in str(caught.value)


def test_default_tools_registers_the_shipped_names(workspace: Workspace) -> None:
    names = {tool.name for tool in default_tools(workspace, StubFetcher())}

    assert names == {
        "read_file",
        "list_directory",
        "create_file",
        "open_url",
        "run_command",
        "list_proposals",
        "review_memory",
    }


async def test_the_memory_tools_say_what_is_missing(workspace: Workspace) -> None:
    tools = {tool.name: tool for tool in default_tools(workspace, StubFetcher())}

    # The tools exist so an agent file can name them; without a service they explain.
    with pytest.raises(ToolError, match="no memory store is connected"):
        await tools["list_proposals"].run({"limit": 50})
    with pytest.raises(ToolError, match="no memory store is connected"):
        await tools["review_memory"].run({"memory_id": "m1", "approve": True})
