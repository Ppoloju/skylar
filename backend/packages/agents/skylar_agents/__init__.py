"""SKYLAR agents: the Phase 9 loop, and the Phase 10 registry, skills and runner.

Implemented in Phases 9 and 10. The code lives in ``packages/agents`` and
imports as ``skylar_agents``, so the ``agents/`` folder of ``AGENTS.md``
definitions at the repository root can never shadow it. See ``idea/``.
"""

from skylar_agents.loop import (
    DEFAULT_MAX_STEPS,
    AgentLoop,
    AgentRun,
    AgentStep,
    Reply,
    RunStatus,
    parse_reply,
)
from skylar_agents.registry import AGENTS_DIR, AgentDefinition, AgentRegistry
from skylar_agents.skills import (
    SKILLS_DIR,
    SkillSpec,
    load_agent_skills,
    load_skill,
    load_skills,
    parse_skill,
    resolve_skills,
)
from skylar_agents.spec import (
    AgentLimits,
    AgentMemory,
    AgentSpec,
    WakeReason,
    load_agent_spec,
    parse_agent_spec,
)

__all__ = [
    "AGENTS_DIR",
    "DEFAULT_MAX_STEPS",
    "SKILLS_DIR",
    "AgentDefinition",
    "AgentLimits",
    "AgentLoop",
    "AgentMemory",
    "AgentRegistry",
    "AgentRun",
    "AgentSpec",
    "AgentStep",
    "Reply",
    "RunStatus",
    "SkillSpec",
    "WakeReason",
    "load_agent_skills",
    "load_agent_spec",
    "load_skill",
    "load_skills",
    "parse_agent_spec",
    "parse_reply",
    "parse_skill",
    "resolve_skills",
]

__version__ = "0.0.0"
