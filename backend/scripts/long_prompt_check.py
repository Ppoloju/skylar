#!/usr/bin/env python
"""Measure how well a model keeps a rule and a fact in a long prompt, live.

`prompt_curve.py` (T2) measures how fast the prefill grows with input length. It
does not say whether the model still obeys an instruction once the prompt is
long. This script is that measurement: one rule, one buried fact, a few prompt
lengths, and the answer checked by exact text instead of by a judge.

Two things are counted per case:

- **Rule kept** — the answer is exactly the one word the rule asked for, in
  lowercase with no punctuation. The lenient column also accepts the right word
  with a capital letter or a full stop, so a style slip is not hidden inside a
  "wrong answer" number.
- **Fact found** — a code buried in the middle of the filler is repeated back.

Needs Ollama on this machine; it is not part of `tasks.py check`.

    cd backend
    uv run python scripts/long_prompt_check.py --model llama3.2:1b
    uv run python scripts/long_prompt_check.py --model llama3.2:1b \\
        --out ../idea/benchmarks/long_prompt.json
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any

from ollama_client import BASE_URL, post

__all__ = ["CASES", "Case", "Result", "build_prompt", "evaluate"]

RULE = "Answer with exactly one word, in lowercase, with no punctuation."
CODE = "BLUE-HERON-42"
QUESTION = "Question: What is the capital of France?"

# Neutral sentences, so the filler carries no hint of the rule or the answer.
FILLER: tuple[str, ...] = (
    "The library keeps its older volumes on the lower shelves.",
    "A thin layer of dust gathered along the wooden rail.",
    "Each box was labelled by hand and stacked with care.",
    "The reading room stayed quiet through the afternoon.",
    "Someone had left a chair pulled out from the long table.",
    "The catalogue listed every title in a narrow column.",
    "A lamp near the window hummed at a low pitch.",
    "The floor creaked in the same place every time.",
    "Rain ran down the glass and blurred the street beyond.",
    "The clock above the door lost two minutes each week.",
    "Visitors signed a book that nobody read afterwards.",
    "The shelves were rearranged twice in the same year.",
    "A cart of returned books waited by the far wall.",
    "The heating came on an hour before opening.",
    "Notes in pencil marked pages that needed repair.",
    "The back room held maps folded into flat drawers.",
    "A wooden ladder leaned against the highest case.",
    "The staff took turns answering the telephone.",
    "Paper clips filled a shallow dish beside the desk.",
    "The building was older than the street around it.",
    "A small sign asked people to keep their voices low.",
    "Sunlight reached the third row for about an hour.",
    "The index cards were typed on a machine long retired.",
    "Nothing in the room had changed since the last audit.",
)


@dataclass(frozen=True, slots=True)
class Case:
    """One prompt shape: where the rule sits, where the fact sits, how long."""

    name: str
    words: int
    rule_at_start: bool
    needle: bool


CASES: tuple[Case, ...] = (
    Case("rule, short prompt", 40, True, False),
    Case("rule at start, 800 words", 800, True, False),
    Case("rule at start, 1600 words", 1600, True, False),
    Case("rule at end, 1600 words", 1600, False, False),
    Case("code at the middle, 1600 words", 1600, False, True),
)


@dataclass(frozen=True, slots=True)
class Result:
    case: str
    prompt_tokens: int
    answer: str
    rule_kept: bool
    lenient: bool
    total_s: float


def _filler(words: int) -> list[str]:
    """Enough filler sentences to reach the requested word count."""
    lines: list[str] = []
    count = 0
    index = 0
    while count < words:
        sentence = FILLER[index % len(FILLER)]
        index += 1
        # A number keeps repeated sentences from being byte-identical, which
        # would let a model answer by pattern alone.
        numbered = f"{sentence[:-1]} ({index})."
        lines.append(numbered)
        count += len(numbered.split())
    return lines


def build_prompt(case: Case) -> str:
    lines = _filler(case.words)
    if case.needle:
        middle = len(lines) // 2
        lines.insert(middle, f"The vault code is {CODE}.")
        tail = "Question: What is the vault code? Answer with the code only."
        return "\n".join(lines) + "\n\n" + tail
    if case.rule_at_start:
        body = RULE + "\n\n" + "\n".join(lines)
    else:
        body = "\n".join(lines) + "\n\n" + RULE
    return body + "\n\n" + QUESTION


def ask(
    model: str, prompt: str, *, predict: int = 24, temperature: float = 0.0
) -> tuple[str, int, float]:
    """One completion; returns the text, the prompt tokens and the seconds."""
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "keep_alive": "5m",
        "options": {"temperature": temperature, "num_predict": predict},
    }
    with post("/api/chat", payload) as response:
        data: dict[str, Any] = json.load(response)
    text = str((data.get("message") or {}).get("content") or "").strip()
    tokens = int(data.get("prompt_eval_count", 0) or 0)
    seconds = float(data.get("total_duration", 0) or 0) / 1e9
    return text, tokens, seconds


def score(case: Case, text: str) -> tuple[bool, bool]:
    answer = text.strip().strip("\"'")
    if case.needle:
        return CODE in answer.upper(), CODE in answer.upper()
    exact = answer == "paris"
    lenient = "paris" in answer.lower()
    return exact, lenient


def evaluate(model: str) -> list[Result]:
    results: list[Result] = []
    for case in CASES:
        text, tokens, seconds = ask(model, build_prompt(case))
        kept, lenient = score(case, text)
        results.append(
            Result(
                case=case.name,
                prompt_tokens=tokens,
                answer=text[:120],
                rule_kept=kept,
                lenient=lenient,
                total_s=round(seconds, 2),
            )
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="llama3.2:1b")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)  # type: ignore[union-attr]
    results = evaluate(args.model)
    print(f"\n{args.model}  (base {BASE_URL})")
    for result in results:
        mark = "ok  " if result.rule_kept else ("STYLE" if result.lenient else "MISS")
        print(
            f"  {mark:<6} {result.case:<34} tokens={result.prompt_tokens:<5} "
            f"{result.total_s:>5.1f}s  A: {result.answer!r}"
        )
    exact = sum(int(r.rule_kept) for r in results)
    lenient = sum(int(r.lenient) for r in results)
    print(f"  {exact}/{len(results)} exact, {lenient}/{len(results)} lenient\n")

    if args.out:
        payload = {
            "model": args.model,
            "base_url": BASE_URL,
            "ran_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "cases": [asdict(r) for r in results],
        }
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
            handle.write("\n")
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
