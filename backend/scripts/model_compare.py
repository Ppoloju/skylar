"""Compare the local Ollama models on accuracy, latency and RAM.

A small, fixed question set is asked of each model with greedy decoding and a
short answer cap, and the latency/RAM numbers come from the same `bench.py`
measurement the Appendix L table uses, so the two agree.

    uv run python scripts/model_compare.py
    uv run python scripts/model_compare.py --models llama3.2:1b llama3.2:3b
    uv run python scripts/model_compare.py --out ../idea/benchmarks/model_compare.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.bench import benchmark_chat, unload  # noqa: E402
from scripts.ollama_client import warm_up  # noqa: E402

QUESTIONS: list[tuple[str, str]] = [
    ("What is 7 + 5? Answer with just the number.", "12"),
    ("What is 9 * 6? Answer with just the number.", "54"),
    ("What is the capital of France? Answer with just the city name.", "paris"),
    ("What is the capital of Japan? Answer with just the city name.", "tokyo"),
    (
        "Read this and answer with the code only: The gate code is K-481. What is the gate code?",
        "k-481",
    ),
    ("Text: The blue folder holds the tax receipts. Which folder holds the tax receipts?", "blue"),
    ("Reply with exactly one word: OK", "ok"),
    ("Which number is larger, 17 or 23? Answer with just the number.", "23"),
    (
        "What language is this sentence written in: "
        "Bonjour tout le monde? Answer with just the language.",
        "french",
    ),
    ("If today is Monday, what day is tomorrow? Answer with just the day.", "tuesday"),
]


@dataclass
class Answer:
    question: str
    expected: str
    raw: str
    passed: bool
    seconds: float


@dataclass
class ModelResult:
    model: str
    accuracy: float
    passed: int
    total: int
    answers: list[Answer]
    latency: dict[str, float] | None
    error: str = ""


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _passed(answer: str, expected: str) -> bool:
    normal = _normalise(answer)
    pattern = r"(?<![\w-])" + re.escape(expected) + r"(?![\w-])"
    return re.search(pattern, normal) is not None


def _ask(model: str, question: str) -> tuple[str, float]:
    import json

    from scripts.ollama_client import post

    started = time.perf_counter()
    text = ""
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": question}],
        "stream": True,
        "options": {"temperature": 0.0, "num_predict": 24},
    }
    with post("/api/chat", payload) as response:
        for raw in response:
            chunk = json.loads(raw)
            text += chunk.get("message", {}).get("content", "")
    return text, round(time.perf_counter() - started, 2)


def run_model(model: str) -> ModelResult:
    answers: list[Answer] = []
    passed = 0
    try:
        warm_up(model)
    except Exception as error:
        return ModelResult(model, 0.0, 0, len(QUESTIONS), answers, None, str(error))
    for question, expected in QUESTIONS:
        try:
            raw, seconds = _ask(model, question)
        except Exception as error:
            raw, seconds = f"ERROR: {error}", 0.0
        ok = _passed(raw, expected)
        passed += int(ok)
        answers.append(Answer(question, expected, raw.strip(), ok, seconds))
    try:
        latency = benchmark_chat(model)
    except Exception as error:
        latency = {"error": str(error)}
    unload(model)
    return ModelResult(
        model=model,
        accuracy=round(passed / len(QUESTIONS), 4) if QUESTIONS else 0.0,
        passed=passed,
        total=len(QUESTIONS),
        answers=answers,
        latency=latency,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=["llama3.2:1b", "llama3.2:3b"])
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    results = [run_model(model) for model in args.models]
    for result in results:
        print(f"\n{result.model}: {result.passed}/{result.total} correct ({result.accuracy:.0%})")
        for answer in result.answers:
            mark = "ok  " if answer.passed else "MISS"
            print(f"  {mark} {answer.expected!r} <- {answer.raw[:80]!r} ({answer.seconds}s)")
        if result.latency:
            print(
                "  latency:",
                f"first token {result.latency.get('ttft_s', '?')}s,",
                f"{result.latency.get('tok_per_s', '?')} tok/s,",
                f"160 tokens {result.latency.get('total_s', '?')}s,",
                f"+{result.latency.get('added_mb', '?')} MB",
            )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps([asdict(result) for result in results], indent=2) + "\n", encoding="utf-8"
        )
        print(f"\nwritten to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
