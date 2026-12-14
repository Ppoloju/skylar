"""The live agent evaluation stays complete: one request per agent, and a page to check."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from skylar_agents.registry import AGENTS_DIR
from skylar_agents.spec import load_agent_spec

ROOT = Path(__file__).resolve().parents[1]


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "eval_agents", ROOT / "scripts" / "eval_agents.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # A module must be registered before it runs, or its dataclasses cannot be built.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_every_case_names_an_agent_that_ships() -> None:
    cases = _script().CASES
    loaded = {
        load_agent_spec(path / "AGENTS.md").name
        for path in AGENTS_DIR.iterdir()
        if (path / "AGENTS.md").is_file()
    }

    assert {case.agent for case in cases} <= loaded
    # At least two requests per agent: one a rule places, one only the model can.
    for agent in loaded:
        assert sum(1 for case in cases if case.agent == agent) >= 2, agent
    assert len(cases) == 12


def test_every_checked_case_names_its_source() -> None:
    cases = _script().CASES

    for case in cases:
        if case.agent in ("research", "verifier"):
            assert case.reference.startswith("https://"), case.request
        if case.agent == "document":
            assert case.reference == "plan.md", case.request


def test_a_verdict_is_read_from_the_answer() -> None:
    verdict = _script()._verdict_supported

    assert verdict("Verdict: supported. The page says so.") is True
    assert verdict("This is contradicted by the page.") is False
    assert verdict("That fact is not in the source.") is False
    assert verdict("I cannot verify that claim.") is None
