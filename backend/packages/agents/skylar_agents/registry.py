"""The agent registry: one `AGENTS.md` per folder, checked before anything runs.

Phase 10.3. `AgentRegistry.load` reads every `agents/<name>/AGENTS.md` with 10.1's
format, resolves the packs its `skills:` list names through 10.2's loader, and
refuses the whole registry — not just the offending agent — when a file, a tool, a
skill or a delegation target does not exist. The app calls it while it is being
built, so one typo stops startup instead of surfacing halfway through a run.

Three rules are worth naming. A folder and its `name` must agree, so an agent is
found by the name the coordinator routes to. A tool must be one the registry holds.
And a tool's risk may not exceed the agent's own `max_risk_level`, so an agent that
says it only reads cannot be handed a tool that writes. The memory-scope rules —
what an agent may read, write and propose to — are 10.1's, checked as each file is
parsed.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from core.errors import ValidationError
from skylar_agents.skills import SKILLS_DIR, SkillSpec, load_skills, resolve_skills
from skylar_agents.spec import AgentSpec, load_agent_spec
from tools.registry import ToolRegistry
from tools.types import RiskLevel

__all__ = ["AGENTS_DIR", "AgentDefinition", "AgentRegistry", "check_tools"]

# `agents/` sits beside `skills/` and `prompts/` in the backend.
AGENTS_DIR = Path(__file__).resolve().parents[3] / "agents"

AGENT_FILE = "AGENTS.md"

# Read is the least an agent can be trusted with; destructive is the most.
_RISK_ORDER: tuple[RiskLevel, ...] = tuple(RiskLevel)


@dataclass(frozen=True, slots=True)
class AgentDefinition:
    """One agent as startup accepted it: its checked file and its resolved packs."""

    spec: AgentSpec
    skills: tuple[SkillSpec, ...]

    @property
    def name(self) -> str:
        return self.spec.name


class AgentRegistry:
    """The agents startup accepted, looked up by the name the coordinator uses."""

    def __init__(self, agents: Mapping[str, AgentDefinition]) -> None:
        self._agents = dict(agents)

    @classmethod
    def load(
        cls,
        *,
        tools: ToolRegistry,
        directory: Path | None = None,
        skills_directory: Path | None = None,
    ) -> AgentRegistry:
        """Load and cross-check `agents/`, or explain the first thing that is wrong.

        `tools` is the registry the runner will offer, so a name an agent lists must
        be a tool that exists. `directory` and `skills_directory` let tests point at
        temporary folders; the app uses `agents/` and `skills/`.
        """
        folder = AGENTS_DIR if directory is None else directory
        if not folder.is_dir():
            raise ValidationError(f"{folder}: the agents folder is missing")
        skills_folder = SKILLS_DIR if skills_directory is None else skills_directory
        available = {skill.name: skill for skill in load_skills(directory=skills_folder)}

        definitions: dict[str, AgentDefinition] = {}
        for child in sorted(folder.iterdir()):
            if not child.is_dir():
                continue
            path = child / AGENT_FILE
            if not path.is_file():
                raise ValidationError(f"{child}: an agent folder holds an {AGENT_FILE}")
            spec = load_agent_spec(path)
            if spec.name != child.name:
                raise ValidationError(
                    f"{path}: the folder {child.name!r} and the agent name {spec.name!r} must match"
                )
            check_tools(spec, tools)
            definitions[spec.name] = AgentDefinition(
                spec=spec,
                skills=resolve_skills(spec, available, source=str(skills_folder)),
            )

        # Delegation is checked once every agent is known, so a target may be defined
        # in any folder order.
        for definition in definitions.values():
            _check_delegation(definition.spec, definitions)
        return cls(definitions)

    def get(self, name: str) -> AgentDefinition:
        """One agent by name, or every name that was loaded."""
        try:
            return self._agents[name]
        except KeyError:
            listed = ", ".join(self.names()) or "none"
            raise ValidationError(f"unknown agent {name!r}; loaded: {listed}") from None

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._agents))

    def __contains__(self, name: object) -> bool:
        return isinstance(name, str) and name in self._agents

    def __len__(self) -> int:
        return len(self._agents)


def check_tools(spec: AgentSpec, tools: ToolRegistry) -> None:
    """Every tool exists, and none of them is above the risk the agent declared."""
    unknown = [name for name in spec.tools if name not in tools]
    if unknown:
        listed = ", ".join(tools.names()) or "none"
        raise ValidationError(
            f"{spec.name}: unknown tool {', '.join(repr(name) for name in unknown)}; "
            f"registered: {listed}"
        )
    ceiling = _RISK_ORDER.index(spec.max_risk_level)
    for name in spec.tools:
        risk = tools.get(name).risk
        if _RISK_ORDER.index(risk) > ceiling:
            raise ValidationError(
                f"{spec.name}: tool {name!r} is {risk.value} risk, above "
                f"max_risk_level {spec.max_risk_level.value}"
            )


def _check_delegation(spec: AgentSpec, loaded: Mapping[str, object]) -> None:
    """An agent may only delegate to agents that were actually loaded."""
    unknown = [name for name in spec.can_delegate_to if name not in loaded]
    if unknown:
        listed = ", ".join(sorted(loaded)) or "none"
        raise ValidationError(
            f"{spec.name}: can_delegate_to names "
            f"{', '.join(repr(name) for name in unknown)}, which no agent file defines; "
            f"loaded: {listed}"
        )
