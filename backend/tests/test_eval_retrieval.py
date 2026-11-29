"""Gate 7's retrieval number, measured by the script the plan asks for."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

from memory import FallbackEmbedder, HashingEmbedder, OllamaEmbedder

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "scripts" / "eval"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "eval_retrieval", ROOT / "scripts" / "eval_retrieval.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # A module must be registered before it runs, or its dataclasses cannot be built.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_the_question_set_names_documents_that_exist() -> None:
    questions = json.loads((FIXTURE / "questions.json").read_text(encoding="utf-8"))
    corpus = {path.name for path in (FIXTURE / "corpus").glob("*.txt")}

    assert len(questions["questions"]) >= 10
    assert all(item["document"] in corpus for item in questions["questions"])
    assert all(item["answer"] for item in questions["questions"])


async def test_retrieval_reaches_the_recorded_target() -> None:
    target = json.loads((FIXTURE / "questions.json").read_text(encoding="utf-8"))["target"]
    results, reached = await _script().score(FIXTURE, HashingEmbedder())

    missed = [
        (result.question, result.expected, result.found) for result in results if not result.passed
    ]
    assert reached >= target, missed


def test_ollama_is_preferred_but_never_required() -> None:
    # Building the embedder must not touch the network, and a stopped Ollama must
    # leave a working embedder behind rather than a failure.
    embedder = _script().build_embedder("ollama", "nomic-embed-text")

    assert isinstance(embedder, FallbackEmbedder)
    assert isinstance(embedder.primary, OllamaEmbedder)
    assert embedder.name == "ollama"
    assert isinstance(_script().build_embedder("hashing", "unused"), HashingEmbedder)


def test_the_script_exits_zero_at_the_target() -> None:
    # The fixture's own target is what `main` reads; this checks the exit code.
    assert _script().main(["--provider", "hashing"]) == 0
