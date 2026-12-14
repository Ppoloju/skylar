"""Phase 9.2: the tools the loop may offer, and how far each one reaches.

`read_file` and `list_directory` only read, so the gate runs them without a
prompt. `create_file` writes, `open_url` reaches the network and `run_command`
starts a process, so the gate asks a person first.

How far a tool may reach is not the gate's business, because an approval is a
person saying yes to a call, not to a path: `Workspace` refuses a path outside
the folder and a sensitive name before the gate looks at the call, and
`run_command` runs an allow-listed program with no shell, inside the folder,
under a timeout and an output cap. Before it starts, the program name is
resolved to a fixed path (task 18): a bare name goes through `shutil.which`, and
the result must exist and sit outside the workspace. A copy of `git.exe` dropped
in the workspace — or found first in some early `PATH` folder inside it —
therefore never runs, because the process is started from the resolved path,
not from the name the model wrote.

`open_url` takes a fetcher rather than importing one: page limits, redirects and
the private-address block list are research's business, and this package keeps
its single workspace dependency on `core`.
"""

from __future__ import annotations

import asyncio
import os
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path, PurePath
from typing import Any, Protocol

from pydantic import BaseModel, Field

from core.config import DEFAULT_TOOL_COMMANDS
from core.errors import PermissionDenied, ToolError, ValidationError
from core.untrusted import UntrustedText
from tools.registry import Tool
from tools.types import RiskLevel, ToolTaint
from tools.workspace import Workspace, is_sensitive_path

__all__ = [
    "COMMAND_TIMEOUT_S",
    "DEFAULT_ALLOWED_COMMANDS",
    "MAX_COMMAND_OUTPUT",
    "MAX_LIST_ENTRIES",
    "MAX_PROPOSALS",
    "MAX_READ_BYTES",
    "MAX_WRITE_CHARS",
    "OPEN_URL_CHARS",
    "CreateFileTool",
    "ListDirectoryTool",
    "ListProposalsTool",
    "MemoryAdmin",
    "OpenUrlTool",
    "ProposedMemory",
    "ReadFileTool",
    "ReviewMemoryTool",
    "RunCommandTool",
    "default_tools",
]

# A tool result reaches a prompt, and a prompt needs the start of a file, not the
# whole of it. `MAX_READ_BYTES` bounds the read; the cap is bytes, not characters.
MAX_READ_BYTES = 64 * 1024
MAX_WRITE_CHARS = 200_000
MAX_LIST_ENTRIES = 200
OPEN_URL_CHARS = 4_000
COMMAND_TIMEOUT_S = 10.0
MAX_COMMAND_OUTPUT = 4_000
# A keeper reviews a queue, not a library: this is how many proposals one look sees.
MAX_PROPOSALS = 200

# The source families a keeper may approve alone: text that came from a page or a
# document can be checked against it. Anything else is the person's to accept.
_CITABLE_SOURCES = ("web:", "document:")
_NO_MEMORY = "no memory store is connected; this tool needs the app's memory service"

# The setting is `TOOL_COMMAND_ALLOWLIST`; this is the default it starts from, so
# the config module owns the one list. A name not on it is refused before approval.
DEFAULT_ALLOWED_COMMANDS: tuple[str, ...] = DEFAULT_TOOL_COMMANDS

# Everything a program needs to start on Windows or POSIX, and nothing that is a
# credential: no SKYLAR_*, no OPENAI_API_KEY, no DATABASE_URL.
_KEEP_ENV = frozenset(
    {
        "APPDATA",
        "COMSPEC",
        "HOME",
        "LANG",
        "LC_ALL",
        "LOCALAPPDATA",
        "PATH",
        "PATHEXT",
        "PROGRAMDATA",
        "PROGRAMFILES",
        "SYSTEMDRIVE",
        "SYSTEMROOT",
        "TEMP",
        "TMP",
        "USERPROFILE",
        "VIRTUAL_ENV",
        "WINDIR",
    }
)


class PathInput(BaseModel):
    """A path relative to the workspace."""

    path: str


class ListDirectoryInput(BaseModel):
    """A folder relative to the workspace; the workspace itself by default."""

    path: str = "."


class CreateFileInput(BaseModel):
    """A path and the text to put in it."""

    path: str
    content: str


class UrlInput(BaseModel):
    """A public http(s) page."""

    url: str


class CommandInput(BaseModel):
    """A program and its arguments, as a list: there is no shell to parse a string."""

    argv: list[str] = Field(min_length=1)


class ProposalsInput(BaseModel):
    """How many proposals to list, newest first."""

    limit: int = Field(default=50, ge=1, le=MAX_PROPOSALS)


class ReviewMemoryInput(BaseModel):
    """One proposal to decide; `approve` false rejects it."""

    memory_id: str = Field(min_length=1)
    approve: bool = True


class FetchedPage(Protocol):
    """What `open_url` needs from a page: where it came from, its title, its text."""

    @property
    def url(self) -> str: ...

    @property
    def title(self) -> str: ...

    @property
    def text(self) -> UntrustedText: ...


class PageSource(Protocol):
    """A fetcher: research's `PageFetcher` satisfies this without being imported."""

    async def fetch(
        self, url: str, *, focus: Sequence[str] = (), max_chars: int | None = None
    ) -> FetchedPage: ...


class ProposedMemory(Protocol):
    """What a proposal shows: its id, its text, and where the text came from.

    The attributes are read-only, which is what a frozen `MemoryEntry` offers.
    """

    @property
    def id(self) -> str: ...

    @property
    def scope(self) -> str: ...

    @property
    def text(self) -> str: ...

    @property
    def source(self) -> str: ...

    @property
    def status(self) -> str: ...


class MemoryAdmin(Protocol):
    """The review queue, as the memory tools need it.

    `MemoryService` satisfies this without being imported, so this package keeps
    its single workspace dependency on `core`.
    """

    async def proposals(self, *, limit: int = 50) -> Sequence[ProposedMemory]: ...

    async def review(self, memory_id: str, *, approve: bool) -> ProposedMemory | None: ...


def _citable(source: str) -> bool:
    """True when a proposal's text can be checked against a page or a document."""
    return source.strip().lower().startswith(_CITABLE_SOURCES)


def _path_argument(arguments: Mapping[str, Any], default: str = "") -> str:
    """The `path` argument if it is text, else the default (or an empty string).

    A missing or wrong-typed argument is the input model's problem: the gate
    turns it into a failed result. The guard only looks at usable paths, so an
    invalid call is reported as invalid, not as a refusal.
    """
    path = arguments.get("path", default)
    return path if isinstance(path, str) else default


class _WorkspaceTool(Tool):
    """A tool whose `path` argument must pass the workspace policy."""

    def __init__(self, workspace: Workspace) -> None:
        self._workspace = workspace

    def guard(self, arguments: Mapping[str, Any]) -> None:
        path = _path_argument(arguments)
        if path.strip():
            self._workspace.check(path)


class ReadFileTool(_WorkspaceTool):
    name = "read_file"
    description = "Read a UTF-8 text file from the workspace."
    risk = RiskLevel.READ
    # A file in the workspace is the person's own material.
    taint = ToolTaint.PRIVATE
    input_model = PathInput

    async def run(self, arguments: dict[str, Any]) -> str:
        requested = str(arguments["path"])
        path = self._workspace.check(requested)
        if not path.exists():
            raise ToolError(f"no such file: {requested}", tool=self.name)
        if not path.is_file():
            raise ToolError(f"not a file: {requested}", tool=self.name)
        raw = await asyncio.to_thread(path.read_bytes)
        text = raw[:MAX_READ_BYTES].decode("utf-8", errors="replace")
        if "\x00" in text[:2048]:
            raise ToolError(f"{requested} looks binary; read_file is for text", tool=self.name)
        note = ""
        if len(raw) > MAX_READ_BYTES:
            note = f"\n[truncated to {MAX_READ_BYTES} bytes of {len(raw)}]"
        return f"{self._workspace.label(path)}\n{text}{note}"


class ListDirectoryTool(_WorkspaceTool):
    name = "list_directory"
    description = "List the files and folders in a workspace directory."
    risk = RiskLevel.READ
    taint = ToolTaint.PRIVATE
    input_model = ListDirectoryInput

    async def run(self, arguments: dict[str, Any]) -> str:
        requested = str(arguments.get("path") or ".")
        path = self._workspace.check(requested)
        if not path.is_dir():
            raise ToolError(f"not a folder: {requested}", tool=self.name)
        entries = await asyncio.to_thread(
            lambda: sorted(
                path.iterdir(), key=lambda entry: (not entry.is_dir(), entry.name.lower())
            )
        )
        lines: list[str] = []
        hidden = 0
        for entry in entries:
            if is_sensitive_path(entry.name):
                hidden += 1
                continue
            if len(lines) >= MAX_LIST_ENTRIES:
                lines.append(f"... more than {MAX_LIST_ENTRIES} entries")
                break
            lines.append(f"{entry.name}/" if entry.is_dir() else entry.name)
        head = f"{self._workspace.label(path) or '.'}: {len(entries)} entries"
        if hidden:
            head += f", {hidden} sensitive name(s) not shown"
        return "\n".join([head, *lines])


class CreateFileTool(_WorkspaceTool):
    name = "create_file"
    description = "Create or overwrite a text file inside the workspace."
    risk = RiskLevel.WRITE
    input_model = CreateFileInput

    async def run(self, arguments: dict[str, Any]) -> str:
        requested = str(arguments["path"])
        content = str(arguments["content"])
        if len(content) > MAX_WRITE_CHARS:
            raise ToolError(
                f"{requested}: {len(content)} characters is more than {MAX_WRITE_CHARS}",
                tool=self.name,
            )
        path = self._workspace.check(requested)
        if path.is_dir():
            raise ToolError(f"{requested} is a folder", tool=self.name)
        existed = path.exists()
        await asyncio.to_thread(path.parent.mkdir, parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_text, content, encoding="utf-8")
        verb = "overwrote" if existed else "wrote"
        return f"{verb} {self._workspace.label(path)} ({len(content)} characters)"


class OpenUrlTool(Tool):
    name = "open_url"
    description = "Fetch a public web page and return its readable text."
    risk = RiskLevel.EXTERNAL
    # A page was written by someone else, so it is untrusted whatever it says.
    taint = ToolTaint.UNTRUSTED
    input_model = UrlInput
    # The page is already an `UntrustedText`; rendering it here is what puts the
    # title and address inside the same fence as the body. The loop must not
    # fence it again, which would escape these tags and nest one fence in another.
    output_is_quoted = True

    def __init__(self, fetcher: PageSource) -> None:
        self._fetcher = fetcher

    async def run(self, arguments: dict[str, Any]) -> str:
        url = str(arguments["url"])
        page = await self._fetcher.fetch(url)
        return page.text.render(max_chars=OPEN_URL_CHARS, heading=f"{page.title} ({page.url})")


def _program_name(program: str) -> str:
    """The name an allow-list holds: no folder, no `.exe`, lowercase."""
    name = PurePath(program.replace("\\", "/")).name.casefold()
    for suffix in (".exe", ".cmd", ".bat"):
        name = name.removesuffix(suffix)
    return name


def _child_env() -> dict[str, str]:
    """The child's environment: the system's, without this process's secrets."""
    return {name: value for name, value in os.environ.items() if name.upper() in _KEEP_ENV}


def _captured(stdout: bytes, stderr: bytes, limit: int) -> str:
    """Both streams as one text block, capped so a chatty command cannot flood a prompt."""
    out = stdout.decode("utf-8", errors="replace").strip()
    err = stderr.decode("utf-8", errors="replace").strip()
    parts: list[str] = [out] if out else []
    if err:
        parts.append(f"stderr:\n{err}")
    body = "\n".join(parts) or "(no output)"
    if len(body) > limit:
        body = f"{body[:limit]}\n[truncated at {limit} characters]"
    return body


class RunCommandTool(Tool):
    name = "run_command"
    description = "Run one allow-listed program inside the workspace, without a shell."
    risk = RiskLevel.DESTRUCTIVE
    # A listed program can reach the network (`git push`), so it is the way out.
    taint = ToolTaint.OUTBOUND
    input_model = CommandInput

    def __init__(
        self,
        workspace: Workspace,
        *,
        allowed: Sequence[str] = DEFAULT_ALLOWED_COMMANDS,
        timeout_s: float = COMMAND_TIMEOUT_S,
        max_output_chars: int = MAX_COMMAND_OUTPUT,
    ) -> None:
        if timeout_s <= 0:
            raise ValidationError("a command timeout must be greater than zero")
        if max_output_chars < 1:
            raise ValidationError("a command output cap must be at least one character")
        self._workspace = workspace
        self._allowed = frozenset(_program_name(program) for program in allowed)
        self._timeout_s = timeout_s
        self._max_output_chars = max_output_chars

    def _check_program(self, program: str) -> None:
        name = _program_name(program)
        if name not in self._allowed:
            listed = ", ".join(sorted(self._allowed)) or "none"
            raise PermissionDenied(f"{name!r} is not an allowed command; allowed: {listed}")

    def _resolve_program(self, program: str) -> str:
        """The fixed path this name runs from, outside the workspace.

        A bare name is found with `shutil.which`, the same search the operating
        system would have done, but done here so the result is checked before
        the child starts. It must exist and must not sit inside the workspace:
        a program the workspace itself supplies is one a read could have planted.
        """
        found = shutil.which(program)
        if found is None:
            raise ToolError(f"no such program on PATH: {program!r}", tool=self.name)
        resolved = Path(found).resolve()
        root = self._workspace.root.resolve()
        if resolved == root or resolved.is_relative_to(root):
            raise PermissionDenied(
                f"{program!r} resolved inside the workspace ({resolved}); "
                "a command must come from outside it"
            )
        return str(resolved)

    @staticmethod
    def _check_sensitive(tokens: Sequence[str]) -> None:
        """Refuse a visible path to a secret, so `cat .env` never even asks."""
        for token in tokens:
            if token.strip():
                reason = is_sensitive_path(token)
                if reason:
                    raise PermissionDenied(f"refusing {token!r}: {reason}")

    def guard(self, arguments: Mapping[str, Any]) -> None:
        argv = arguments.get("argv")
        if not isinstance(argv, list) or not argv or not isinstance(argv[0], str):
            return
        if not argv[0].strip():
            return
        self._check_program(argv[0])
        self._check_sensitive([token for token in argv if isinstance(token, str)])

    async def run(self, arguments: dict[str, Any]) -> str:
        argv = [str(part) for part in arguments["argv"]]
        self._check_program(argv[0])
        self._check_sensitive(argv)
        root = self._workspace.root
        await asyncio.to_thread(root.mkdir, parents=True, exist_ok=True)
        # Resolve first, then start from the fixed path: the name the model wrote
        # never reaches the operating system's PATH search.
        executable = self._resolve_program(argv[0])
        process = await asyncio.create_subprocess_exec(
            executable,
            *argv[1:],
            cwd=root,
            env=_child_env(),
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=self._timeout_s)
        except TimeoutError:
            process.kill()
            await process.wait()
            raise ToolError(
                f"{_program_name(argv[0])} did not finish within {self._timeout_s:g}s",
                tool=self.name,
            ) from None
        body = _captured(stdout, stderr, self._max_output_chars)
        return f"{_program_name(argv[0])} exited {process.returncode}\n{body}"


class ListProposalsTool(Tool):
    name = "list_proposals"
    description = "List the memory proposals that are waiting for review."
    risk = RiskLevel.READ
    taint = ToolTaint.PRIVATE
    input_model = ProposalsInput

    def __init__(self, memory: MemoryAdmin | None) -> None:
        self._memory = memory

    async def run(self, arguments: dict[str, Any]) -> str:
        memory = self._memory
        if memory is None:
            raise ToolError(_NO_MEMORY, tool=self.name)
        limit = int(arguments.get("limit") or 50)
        proposals = await memory.proposals(limit=limit)
        if not proposals:
            return "No memory proposals are waiting for review."
        lines = [f"{len(proposals)} proposal(s) waiting for review:"]
        for entry in proposals:
            where = "cited" if _citable(entry.source) else "no page or document"
            lines.append(f"- {entry.id} [{entry.scope}, {where}] {entry.text}")
        return "\n".join(lines)


class ReviewMemoryTool(Tool):
    name = "review_memory"
    description = "Approve or reject one proposed memory; approving needs a cited source."
    risk = RiskLevel.WRITE
    input_model = ReviewMemoryInput

    def __init__(self, memory: MemoryAdmin | None) -> None:
        self._memory = memory

    async def run(self, arguments: dict[str, Any]) -> str:
        memory = self._memory
        if memory is None:
            raise ToolError(_NO_MEMORY, tool=self.name)
        memory_id = str(arguments["memory_id"]).strip()
        approve = bool(arguments.get("approve", True))
        waiting = {entry.id: entry for entry in await memory.proposals(limit=MAX_PROPOSALS)}
        entry = waiting.get(memory_id)
        if entry is None:
            raise ToolError(
                f"no proposal {memory_id!r}; list_proposals shows what is waiting",
                tool=self.name,
            )
        if approve and not _citable(entry.source):
            raise ToolError(
                f"{memory_id} came from {entry.source or 'no source'} and cites no page or "
                "document, so a person has to approve it; reject it or leave it waiting",
                tool=self.name,
            )
        reviewed = await memory.review(memory_id, approve=approve)
        if reviewed is None:
            raise ToolError(f"{memory_id} is no longer proposed", tool=self.name)
        verb = "Approved" if approve else "Rejected"
        return f"{verb} {memory_id} ({reviewed.scope}): {reviewed.text}"


def default_tools(
    workspace: Workspace,
    fetcher: PageSource,
    *,
    memory: MemoryAdmin | None = None,
    allowed_commands: Sequence[str] = DEFAULT_ALLOWED_COMMANDS,
) -> list[Tool]:
    """The Phase 9 and 10 tools, ready for a registry and the permission gate.

    Pass `Settings.tool_command_allowlist` as `allowed_commands`: that setting is
    the list a person chose, and this default is only what an unconfigured tool uses.
    Pass the app's `MemoryService` as `memory`, so a keeper can read the review
    queue; with `None` the two memory tools still exist and say what is missing.
    """
    return [
        ReadFileTool(workspace),
        ListDirectoryTool(workspace),
        CreateFileTool(workspace),
        OpenUrlTool(fetcher),
        RunCommandTool(workspace, allowed=allowed_commands),
        ListProposalsTool(memory),
        ReviewMemoryTool(memory),
    ]
