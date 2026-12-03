"""SKYLAR agents: the Phase 9 loop, and the Phase 10 registry and runner.

Implemented in Phases 9 and 10. Note the code lives in ``packages/agents``;
the agent definition files live in ``agents/`` at the repository root.
See ``idea/``.
"""

from agents.loop import (
    DEFAULT_MAX_STEPS,
    AgentLoop,
    AgentRun,
    AgentStep,
    Reply,
    RunStatus,
    parse_reply,
)

__all__ = [
    "DEFAULT_MAX_STEPS",
    "AgentLoop",
    "AgentRun",
    "AgentStep",
    "Reply",
    "RunStatus",
    "parse_reply",
]

__version__ = "0.0.0"
