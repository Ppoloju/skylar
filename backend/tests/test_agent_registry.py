"""Phase 10.3: the agent registry, and the mistakes it refuses at startup.

The first test is the real `agents/` folder: the three Phase 10 agents, each loaded
with 10.1's format and its packs resolved by 10.2's loader. The rest are what a person
can get wrong in an `AGENTS.md` — a tool that does not exist, a tool above the agent's
own risk, a skill it cannot have, a delegation target nobody defines, a folder that
does not match its name, and a field this version does not know. The last test proves
the app builds through this loader, so a broken file stops startup rather than one
run later.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from core.config import Settings
from core.errors import ValidationError
from research import PageFetcher
from skylar_agents.registry import AGENTS_DIR, AgentDefinition, AgentRegistry
from skylar_api.main import create_app
from tools.builtin import default_tools
from tools.registry import ToolRegistry
from tools.types import RiskLevel
from tools.workspace import Workspace


def _tools(tmp_path: Path) -> ToolRegistry:
    """The tools SKYLAR ships, the catalogue agent files are checked against."""
    registry = ToolRegistry()
    registry.register_all(default_tools(Workspace(tmp_path / "workspace"), PageFetcher()))
    return registry


def _file(
    name: str = "research",
    *,
    tools: str = "[read_file]",
    risk: str = "read",
    skills: str = "",
    delegate: str = "",
    extra: str = "",
) -> str:
    fields = [
        f"name: {name}",
        "role: researcher",
        f"description: Agent {name}",
        f"tools: {tools}",
        f"max_risk_level: {risk}",
    ]
    if skills:
        fields.append(f"skills: {skills}")
    if delegate:
        fields.append(f"can_delegate_to: {delegate}")
    if extra:
        fields.append(extra)
    return "---\n" + "\n".join(fields) + "\n---\nDo the job.\n"


def _folder(root: Path, name: str, text: str | None = None) -> Path:
    folder = root / name
    folder.mkdir(parents=True)
    (folder / "AGENTS.md").write_text(text if text is not None else _file(name), encoding="utf-8")
    return folder


def test_the_shipped_registry_loads_the_phase_ten_agents(tmp_path: Path) -> None:
    registry = AgentRegistry.load(tools=_tools(tmp_path))

    assert AGENTS_DIR.is_dir()
    assert registry.names() == ("document", "memory-keeper", "notes", "research", "verifier")
    assert len(registry) == 5 and "research" in registry and "mail" not in registry

    research = registry.get("research")
    assert isinstance(research, AgentDefinition)
    assert research.name == "research"
    assert research.spec.tools == ("open_url", "read_file")
    assert [skill.name for skill in research.skills] == ["cite-sources", "summarize-page"]

    notes = registry.get("notes")
    assert notes.spec.max_risk_level is RiskLevel.WRITE
    assert notes.skills == ()

    # Every pack an agent loads names only tools that agent actually has.
    for name in registry.names():
        agent = registry.get(name)
        for skill in agent.skills:
            assert set(skill.allowed_tools) <= set(agent.spec.tools)


def test_a_folder_and_its_agent_name_must_match(tmp_path: Path) -> None:
    _folder(tmp_path, "researcher", _file("research"))

    with pytest.raises(ValidationError, match="must match"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)


def test_a_folder_without_an_AGENTS_md_is_refused(tmp_path: Path) -> None:
    (tmp_path / "research").mkdir()

    with pytest.raises(ValidationError, match=r"holds an AGENTS\.md"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)


def test_a_missing_agents_folder_names_the_path(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="agents folder is missing"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path / "absent")


def test_an_unknown_tool_stops_the_registry(tmp_path: Path) -> None:
    _folder(tmp_path, "research", _file(tools="[read_file, rad_file]"))

    with pytest.raises(ValidationError) as caught:
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)

    message = str(caught.value)
    assert "research" in message and "rad_file" in message
    assert "read_file" in message  # the registered names, so a typo is obvious


def test_a_tool_above_the_agents_risk_ceiling_is_refused(tmp_path: Path) -> None:
    _folder(tmp_path, "research", _file(tools="[read_file, create_file]", risk="read"))

    with pytest.raises(ValidationError, match="above max_risk_level read"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)


def test_an_unknown_skill_stops_the_registry(tmp_path: Path) -> None:
    _folder(
        tmp_path,
        "research",
        _file(
            tools="[open_url, read_file]",
            risk="external",
            skills="[cite-sources, ghost-writer]",
        ),
    )

    with pytest.raises(ValidationError) as caught:
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)

    message = str(caught.value)
    assert "research" in message and "ghost-writer" in message
    assert "cite-sources" in message


def test_a_skill_cannot_name_a_tool_the_agent_lacks(tmp_path: Path) -> None:
    _folder(tmp_path, "research", _file(tools="[read_file]", skills="[summarize-page]"))

    with pytest.raises(ValidationError, match="open_url"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)


def test_delegation_to_an_agent_nobody_defines_is_refused(tmp_path: Path) -> None:
    _folder(tmp_path, "research", _file(delegate="[ghost]"))

    with pytest.raises(ValidationError) as caught:
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)

    message = str(caught.value)
    assert "research" in message and "ghost" in message
    assert "loaded: research" in message


def test_an_unknown_field_and_an_unknown_scope_stop_the_registry(tmp_path: Path) -> None:
    _folder(tmp_path, "research", _file(extra="tool: [read_file]"))
    with pytest.raises(ValidationError, match="tool"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)

    other = tmp_path / "other"
    _folder(other, "research", _file(extra="memory:\n  read: [vault]"))
    with pytest.raises(ValidationError, match="vault"):
        AgentRegistry.load(tools=_tools(tmp_path), directory=other)


def test_an_unknown_agent_names_the_ones_that_loaded(tmp_path: Path) -> None:
    _folder(tmp_path, "research")
    registry = AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)

    with pytest.raises(ValidationError) as caught:
        registry.get("ghost")

    message = str(caught.value)
    assert "ghost" in message and "research" in message


def test_an_empty_agents_folder_loads_nothing(tmp_path: Path) -> None:
    registry = AgentRegistry.load(tools=_tools(tmp_path), directory=tmp_path)

    assert len(registry) == 0
    assert registry.names() == ()


def test_the_app_refuses_to_start_with_a_broken_agents_folder(
    settings_factory: Callable[..., Settings], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agents = tmp_path / "agents"
    _folder(agents, "research", _file(tools="[teleport]"))
    monkeypatch.setattr("skylar_agents.registry.AGENTS_DIR", agents)

    with pytest.raises(ValidationError, match="teleport"):
        create_app(settings_factory())


def test_the_app_builds_with_the_loaded_registry(
    settings_factory: Callable[..., Settings],
) -> None:
    app = create_app(settings_factory())

    assert app.state.agents.names() == (
        "document",
        "memory-keeper",
        "notes",
        "research",
        "verifier",
    )
