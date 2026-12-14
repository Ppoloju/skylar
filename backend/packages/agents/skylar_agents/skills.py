"""`SKILL.md` instruction packs: one folder per skill, loaded per agent.

Phase 10.2. A skill is reusable instructions an agent names in its `skills:` list —
how to cite a source, how to summarise a page — kept out of the agent file so two
agents share one copy. The shape follows the agentskills.io convention ADR-006
adopted: `skills/<name>/SKILL.md`, with `name`, `description` and an optional
`allowed_tools` in the front matter and the instructions in the body.

A skill can never widen what an agent may do. `allowed_tools` is a narrowing, so it
must be a subset of the agent's own `tools`; a pack that names a tool its agent does
not have is refused at load instead of failing halfway through a run, and the
permission gate still checks every call the model proposes.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from pathlib import Path

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)
from pydantic import (
    ValidationError as PydanticValidationError,
)

from core.errors import ValidationError
from skylar_agents.frontmatter import readable_errors, split_front_matter
from skylar_agents.spec import AgentSpec

__all__ = [
    "SKILLS_DIR",
    "SkillSpec",
    "load_agent_skills",
    "load_skill",
    "load_skills",
    "parse_skill",
    "resolve_skills",
    "skill_tools_beyond",
]

# `skills/` sits beside `api/` and `packages/` in the backend, like `prompts/`.
SKILLS_DIR = Path(__file__).resolve().parents[3] / "skills"

SKILL_FILE = "SKILL.md"


class SkillSpec(BaseModel):
    """One skill as its file describes it, with the body kept as `instructions`."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,31}$")
    description: str = Field(min_length=1)
    # The tools this pack's instructions may use; never tools the agent lacks.
    allowed_tools: tuple[str, ...] = ()
    instructions: str

    @field_validator("description")
    @classmethod
    def _needs_description(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("the description says when to use the skill and cannot be empty")
        return value.strip()

    @field_validator("allowed_tools")
    @classmethod
    def _no_duplicates(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(value)) != len(value):
            raise ValueError("lists may not repeat an entry")
        return value

    @field_validator("instructions")
    @classmethod
    def _needs_instructions(cls, value: str) -> str:
        if not value.strip():
            raise ValueError(
                "the body after the front matter is the instructions and cannot be empty"
            )
        return value.strip()


def parse_skill(text: str, *, source: str = SKILL_FILE) -> SkillSpec:
    """Check one skill file's text: front matter between `---` lines, then the body."""
    fields, body = split_front_matter(text, source=source, label="a skill file")
    try:
        return SkillSpec(instructions=body, **fields)
    except PydanticValidationError as error:
        raise ValidationError(f"{source}: {readable_errors(error)}") from error


def load_skill(path: Path) -> SkillSpec:
    """Read and check one `skills/<name>/SKILL.md`; the path is in every error."""
    if path.name != SKILL_FILE:
        raise ValidationError(
            f"{path}: a skill file is named {SKILL_FILE}, in a folder named after the skill"
        )
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ValidationError(f"{path}: cannot read the skill file: {error}") from error
    skill = parse_skill(text, source=str(path))
    folder = path.parent.name
    if folder != skill.name:
        raise ValidationError(
            f"{path}: the folder {folder!r} and the skill name {skill.name!r} must match"
        )
    return skill


def load_skills(*, directory: Path | None = None) -> tuple[SkillSpec, ...]:
    """Load every pack in `skills/`, sorted by name; a broken folder stops startup."""
    folder = SKILLS_DIR if directory is None else directory
    if not folder.is_dir():
        raise ValidationError(f"{folder}: the skills folder is missing")
    skills: list[SkillSpec] = []
    for child in sorted(folder.iterdir()):
        if not child.is_dir():
            continue
        path = child / SKILL_FILE
        if not path.is_file():
            raise ValidationError(f"{child}: a skill folder holds a {SKILL_FILE}")
        skills.append(load_skill(path))
    return tuple(skills)


def load_agent_skills(agent: AgentSpec, *, directory: Path | None = None) -> tuple[SkillSpec, ...]:
    """The packs one agent names, in the order it names them, or why it cannot have them."""
    folder = SKILLS_DIR if directory is None else directory
    available = {skill.name: skill for skill in load_skills(directory=folder)}
    return resolve_skills(agent, available, source=str(folder))


def skill_tools_beyond(skills: Sequence[SkillSpec], tools: Collection[str]) -> dict[str, str]:
    """Tools the packs name that the run does not hold, mapped to the pack that named them.

    Loading refuses such a pack, so this is normally empty. The runner passes the
    result to its gate anyway, so a pack added after startup — or one built by
    hand — is refused at call time, with the pack named in the audit line.
    """
    return {
        tool: skill.name for skill in skills for tool in skill.allowed_tools if tool not in tools
    }


def resolve_skills(
    agent: AgentSpec, available: Mapping[str, SkillSpec], *, source: str = "the skills folder"
) -> tuple[SkillSpec, ...]:
    """Pick one agent's packs out of a folder that is already loaded.

    The registry loads the folder once and resolves every agent against it; scripts
    and single-agent callers use `load_agent_skills` above.
    """
    chosen: list[SkillSpec] = []
    for name in agent.skills:
        skill = available.get(name)
        if skill is None:
            listing = ", ".join(sorted(available)) or "none"
            raise ValidationError(
                f"{agent.name}: skill {name!r} is not in {source}; available: {listing}"
            )
        missing = [tool for tool in skill.allowed_tools if tool not in agent.tools]
        if missing:
            raise ValidationError(
                f"{agent.name}: skill {name!r} uses {', '.join(missing)}, "
                "which the agent's tools list does not have"
            )
        chosen.append(skill)
    return tuple(chosen)
