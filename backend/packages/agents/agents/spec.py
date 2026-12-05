"""The `AGENTS.md` format: YAML front matter checked by Pydantic.

Phase 10.1. One agent is one folder with an `AGENTS.md`; the front matter says what
the agent may do — its tools, memory scopes, risk ceiling, limits and when it wakes —
and the body is its instructions. The fields are the ones Section 12.2 names, and
nothing else: every model here forbids unknown fields, so a typo or an idea from a
newer version of SKYLAR cannot quietly widen what an agent may do.

This module only defines and checks the format. Loading a folder of agents at startup
is 10.3, and `SKILL.md` packs are 10.2.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)
from pydantic import (
    ValidationError as PydanticValidationError,
)

from core.errors import ValidationError
from tools.types import RiskLevel

__all__ = [
    "AgentLimits",
    "AgentMemory",
    "AgentSpec",
    "WakeReason",
    "load_agent_spec",
    "parse_agent_spec",
]

# `task_assigned` is the prototype's only trigger; `schedule` is reserved for the
# scheduler phase, and is accepted here so a file can say what it needs.
WakeReason = Literal["task_assigned", "schedule"]

_SCOPES = ("user", "shared", "agent", "task")


class AgentMemory(BaseModel):
    """Which scopes an agent may read, write and propose to.

    The defaults are the narrowest ones that let an agent work: its own task's notes.
    Anything wider has to be written down in the file.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    read: tuple[str, ...] = ("task",)
    write: tuple[str, ...] = ("task",)
    propose_to: tuple[str, ...] = ()


class AgentLimits(BaseModel):
    """Budgets in steps, tokens and seconds — never money: the default is free."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    max_steps: int = Field(default=8, ge=1, le=32)
    max_tokens_per_run: int = Field(default=6000, ge=256)
    max_runtime_seconds: int = Field(default=120, ge=1, le=3600)


class AgentSpec(BaseModel):
    """One agent as its file describes it, with the body kept as `instructions`."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,31}$")
    role: str = Field(min_length=1)
    description: str = Field(min_length=1)
    # A routing hint the model selector understands ("fast-or-deep"), not a model name.
    model: str = "default"
    skills: tuple[str, ...] = ()
    tools: tuple[str, ...] = ()
    max_risk_level: RiskLevel = RiskLevel.READ
    memory: AgentMemory = Field(default_factory=AgentMemory)
    limits: AgentLimits = Field(default_factory=AgentLimits)
    wake_on: tuple[WakeReason, ...] = ("task_assigned",)
    can_delegate_to: tuple[str, ...] = ()
    instructions: str

    @field_validator("skills", "tools", "can_delegate_to")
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

    @model_validator(mode="after")
    def _memory_rules(self) -> AgentSpec:
        """The scope rules from Appendix H, checked where they can be checked."""
        for scope in self.memory.read:
            problem = _scope_problem(scope, where="read", agent=self.name)
            if problem:
                raise ValueError(problem)
        for scope in self.memory.write:
            problem = _scope_problem(scope, where="write", agent=self.name)
            if problem:
                raise ValueError(problem)
        for scope in self.memory.propose_to:
            problem = _scope_problem(scope, where="propose_to", agent=self.name)
            if problem:
                raise ValueError(problem)
        return self


def _scope_problem(scope: str, *, where: str, agent: str) -> str | None:
    """Why this scope is not allowed in this list, or None when it is."""
    name, _, qualifier = scope.partition(":")
    if name not in _SCOPES:
        return (
            f"memory.{where}: {scope!r} is not a scope; use user, shared, agent:<id> or task:<id>"
        )
    if name in {"user", "shared"} and qualifier:
        return f"memory.{where}: {scope!r} takes no qualifier"
    if name == "agent" and not qualifier:
        return f"memory.{where}: {scope!r} must name whose notes, as in agent:{agent}"
    if where == "read":
        return None
    if where == "write":
        if name in {"user", "shared"}:
            return (
                f"memory.write: {scope!r} cannot be written directly; shared facts are proposals "
                "(memory.propose_to) and user facts need approval"
            )
        if name == "agent" and qualifier != agent:
            return f"memory.write: an agent writes only its own notes, as in agent:{agent}"
        return None
    if scope != "shared":
        return f"memory.propose_to: {scope!r} is not a proposal target; only shared takes proposals"
    return None


def parse_agent_spec(text: str, *, source: str = "AGENTS.md") -> AgentSpec:
    """Check one agent file's text: front matter between `---` lines, then the body.

    Raises `core.errors.ValidationError` with the source and the field named, so a
    registry can refuse to start without the caller reading a traceback.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValidationError(
            f"{source}: an agent file starts with YAML front matter between --- lines"
        )
    closing = next(
        (index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None
    )
    if closing is None:
        raise ValidationError(f"{source}: the front matter is not closed with a second --- line")
    try:
        fields = yaml.safe_load("\n".join(lines[1:closing]))
    except yaml.YAMLError as error:
        raise ValidationError(f"{source}: the front matter is not valid YAML: {error}") from error
    if not isinstance(fields, dict):
        raise ValidationError(f"{source}: the front matter must be a mapping of fields")
    if "instructions" in fields:
        raise ValidationError(
            f"{source}: instructions belong in the body after the front matter, "
            "not in the front matter"
        )
    body = "\n".join(lines[closing + 1 :])
    try:
        return AgentSpec(instructions=body, **fields)
    except PydanticValidationError as error:
        raise ValidationError(f"{source}: {_readable(error)}") from error


def load_agent_spec(path: Path) -> AgentSpec:
    """Read and check one `AGENTS.md` from disk; the path is in every error."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ValidationError(f"{path}: cannot read the agent file: {error}") from error
    return parse_agent_spec(text, source=str(path))


def _readable(error: PydanticValidationError) -> str:
    """Pydantic's errors as one line a person can act on."""
    parts: list[str] = []
    for item in error.errors():
        location = ".".join(str(part) for part in item["loc"]) or "front matter"
        parts.append(f"{location}: {item['msg']}")
    return "; ".join(parts)
