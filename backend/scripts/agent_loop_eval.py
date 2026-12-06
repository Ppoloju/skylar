"""Measure whether the agent loop chooses a tool, per model, live.

The loop's own tests use a scripted model, so they prove the plumbing and say
nothing about whether a real model reaches for a tool. This script is the honest
measurement: a handful of questions whose answers are not in the conversation,
one that needs no tool at all, and the call (or absence of one) recorded.

Needs Ollama on this machine; it is not part of `tasks.py check`.

    cd backend
    uv run python scripts/agent_loop_eval.py --model llama3.2:1b
    uv run python scripts/agent_loop_eval.py --model llama3.2:1b --model llama3.2:3b

Each case names the tool that should be called, or `None` when none should be.
A run passes when it called exactly that tool and answered in one call; the
summary prints per model, so a change to the prompt or provider can be compared
instead of assumed.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel

from llm.providers import OllamaProvider
from skylar_agents.loop import AgentLoop, AgentRun
from tools.audit import InMemoryAuditLog
from tools.permissions import PermissionGate
from tools.registry import Tool, ToolRegistry
from tools.types import RiskLevel

__all__ = ["CASE_SET", "Case", "evaluate"]

SENTENCE = "the quick brown fox jumps over the lazy dog"
FILE_BODY = "The meeting is at 4pm in room 2."


class TextInput(BaseModel):
    text: str


class PathInput(BaseModel):
    path: str


class NoInput(BaseModel):
    pass


@dataclass(frozen=True, slots=True)
class Case:
    """One question, the tool it should make the model call, and why."""

    question: str
    tool: str | None


# Two obviously-unknowable facts (the clock, a file) and a count, plus two
# questions whose answers are in the model's head. The last two catch a loop
# that calls a tool when it does not need one.
CASE_SET: tuple[Case, ...] = (
    Case("What is the current date and time?", "clock"),
    Case("What does the file notes.txt say?", "read_file"),
    Case(f"How many words are in this sentence: {SENTENCE}?", "word_count"),
    Case("What is the capital of France?", None),
    Case("What is 2 + 2?", None),
)


class WordCountTool(Tool):
    name = "word_count"
    description = "Count the words in a piece of text."
    risk = RiskLevel.READ
    input_model = TextInput

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls.append(dict(arguments))
        return str(len(str(arguments["text"]).split()))


class ClockTool(Tool):
    name = "clock"
    description = "Read the current date and time on this machine."
    risk = RiskLevel.READ
    input_model = NoInput

    async def run(self, arguments: dict[str, Any]) -> str:
        del arguments
        return datetime.now(UTC).isoformat(timespec="seconds")


class ReadFileTool(Tool):
    name = "read_file"
    description = "Read a text file from the workspace and return its contents."
    risk = RiskLevel.READ
    input_model = PathInput

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def run(self, arguments: dict[str, Any]) -> str:
        self.calls.append(dict(arguments))
        return FILE_BODY


def _loop(
    base_url: str, model: str, temperature: float, max_steps: int
) -> tuple[AgentLoop, ToolRegistry]:
    registry = ToolRegistry()
    registry.register_all([WordCountTool(), ClockTool(), ReadFileTool()])
    gate = PermissionGate(registry, InMemoryAuditLog())
    loop = AgentLoop(
        gate=gate,
        llm=OllamaProvider(base_url, model),
        max_steps=max_steps,
        temperature=temperature,
    )
    return loop, registry


async def evaluate(
    model: str, *, base_url: str, temperature: float, max_steps: int
) -> list[tuple[Case, AgentRun]]:
    """Run every case once, on a fresh loop, and return what happened."""
    loop, _ = _loop(base_url, model, temperature, max_steps)
    results: list[tuple[Case, AgentRun]] = []
    for case in CASE_SET:
        results.append((case, await loop.run(case.question)))
    return results


def _called(run: AgentRun) -> list[str]:
    return [step.call.tool for step in run.steps if step.call is not None]


def _answered(run: AgentRun) -> bool:
    """A raw JSON blob is not an answer, however non-empty it looks."""
    answer = run.answer.strip()
    if not answer:
        return False
    if answer.startswith("{"):
        with contextlib.suppress(json.JSONDecodeError):
            json.loads(answer)
            return False
    return True


def report(model: str, results: list[tuple[Case, AgentRun]]) -> int:
    """Print each case and return how many chose the expected tool."""
    passed = 0
    print(f"\n{model}")
    for case, run in results:
        calls = _called(run)
        ok = calls == ([case.tool] if case.tool else []) and _answered(run)
        passed += int(ok)
        expected = case.tool or "no tool"
        print(f"  {'ok  ' if ok else 'MISS'} expected {expected:<10} got {calls or 'none'}")
        print(f"       Q: {case.question}")
        print(f"       A: {run.answer[:120]!r}")
    print(f"  {passed}/{len(results)} chose the expected tool and answered")
    return passed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", required=True, dest="models")
    parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--max-steps", type=int, default=4)
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)  # type: ignore[union-attr]
    totals = 0
    for model in args.models:
        results = asyncio.run(
            evaluate(
                model,
                base_url=args.base_url,
                temperature=args.temperature,
                max_steps=args.max_steps,
            )
        )
        totals += report(model, results)
    print(f"\n{totals} of {len(args.models) * len(CASE_SET)} cases passed")


if __name__ == "__main__":
    main()
