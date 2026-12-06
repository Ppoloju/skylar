"""SKYLAR agents: the Phase 9 loop, and the Phase 10 registry and runner.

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
from skylar_agents.spec import (
    AgentLimits,
    AgentMemory,
    AgentSpec,
    WakeReason,
    load_agent_spec,
    parse_agent_spec,
)

__all__ = [
    "DEFAULT_MAX_STEPS",
    "AgentLimits",
    "AgentLoop",
    "AgentMemory",
    "AgentRun",
    "AgentSpec",
    "AgentStep",
    "Reply",
    "RunStatus",
    "WakeReason",
    "load_agent_spec",
    "parse_agent_spec",
    "parse_reply",
]

__version__ = "0.0.0"
