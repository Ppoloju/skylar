"""SKYLAR LLM layer: providers, router, retries and fallback.

Implemented in Phase 3. See ``idea/02-architecture.md``.
"""

from llm.cloud import CloudProvider
from llm.providers import FakeProvider, LLMProvider, OllamaProvider, build_provider
from llm.router import Route, Router, build_router
from llm.types import Completion, Usage

__version__ = "0.0.0"

__all__ = [
    "CloudProvider",
    "Completion",
    "FakeProvider",
    "LLMProvider",
    "OllamaProvider",
    "Route",
    "Router",
    "Usage",
    "build_provider",
    "build_router",
]
