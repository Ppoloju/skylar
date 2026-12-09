"""SKYLAR agents: the Phase 9 loop, and the Phase 10 registry, skills and runner.

Implemented in Phases 9 and 10. The code lives in ``packages/agents`` and
imports as ``skylar_agents``, so the ``agents/`` folder of ``AGENTS.md``
definitions at the repository root can never shadow it. See ``idea/``.
"""

from skylar_agents.budgets import (
    DEFAULT_MAX_CONCURRENT_RUNS,
    BudgetStop,
    ConcurrencyLimit,
    ConcurrencyLimiter,
    DailyBudget,
    DailyUsage,
    RunBudget,
    StopReason,
    day_key,
)
from skylar_agents.coordinator import (
    RULES,
    Coordinator,
    CoordinatorResult,
    CoordinatorStore,
    Route,
    Router,
    RouteRule,
    Source,
    sources_from,
)
from skylar_agents.loop import (
    DEFAULT_MAX_STEPS,
    AgentLoop,
    AgentRun,
    AgentStep,
    Reply,
    RunStatus,
    parse_reply,
)
from skylar_agents.registry import AGENTS_DIR, AgentDefinition, AgentRegistry, check_tools
from skylar_agents.runner import (
    AgentMemoryView,
    AgentRunner,
    MemoryReader,
    compose_prompt,
    runner_tools,
)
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
from skylar_agents.tasks import (
    FINAL_STATUSES,
    MAX_DEPTH,
    STATUSES,
    Task,
    check_assignment,
    check_creator,
)

__all__ = [
    "AGENTS_DIR",
    "DEFAULT_MAX_CONCURRENT_RUNS",
    "DEFAULT_MAX_STEPS",
    "FINAL_STATUSES",
    "MAX_DEPTH",
    "RULES",
    "SKILLS_DIR",
    "STATUSES",
    "AgentDefinition",
    "AgentLimits",
    "AgentLoop",
    "AgentMemory",
    "AgentMemoryView",
    "AgentRegistry",
    "AgentRun",
    "AgentRunner",
    "AgentSpec",
    "AgentStep",
    "BudgetStop",
    "ConcurrencyLimit",
    "ConcurrencyLimiter",
    "Coordinator",
    "CoordinatorResult",
    "CoordinatorStore",
    "DailyBudget",
    "DailyUsage",
    "MemoryReader",
    "Reply",
    "Route",
    "RouteRule",
    "Router",
    "RunBudget",
    "RunStatus",
    "SkillSpec",
    "Source",
    "StopReason",
    "Task",
    "WakeReason",
    "check_assignment",
    "check_creator",
    "check_tools",
    "compose_prompt",
    "day_key",
    "load_agent_skills",
    "load_agent_spec",
    "load_skill",
    "load_skills",
    "parse_agent_spec",
    "parse_reply",
    "parse_skill",
    "resolve_skills",
    "runner_tools",
    "sources_from",
]

__version__ = "0.0.0"
