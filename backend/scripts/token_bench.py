#!/usr/bin/env python
"""T1: run a fixed prompt set through the local model and check the spread.

`modules/sentinelmind/research.md` section 41 asks one question before any token saving is claimed:
can the numbers be trusted? This runs the same prompts several times, records
tokens in and out, time to first token, tokens per second and the highest memory
the Ollama processes reached, and prints one row per prompt. A metric whose runs
range by 10% or more of its median is flagged, because a saving smaller than that
cannot be told apart from noise.

    uv run python scripts/token_bench.py
    uv run python scripts/token_bench.py --model gemma3n:latest --runs 5
    uv run python scripts/token_bench.py --json t1.json

TTFT is the wait a user feels, but it is two costs added together: loading the
weights and reading the prompt. `load s` and `prefill s` are printed as their own
columns, because a token saving can only move the second one and a number that
mostly measures disk speed would hide it.

Every call is cold: the model is unloaded between runs, because Ollama answers a
repeated prompt from its KV cache and a cached repeat skips the prefill. That is
what makes repeats comparable. The Ollama calls and the memory probe are shared
with `bench.py` through `ollama_client.py`, so both time the same events.

Only the standard library is used. The prompts are fixed on purpose: changing
them changes the numbers, so they live here, versioned with this file.
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import urllib.error
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from ollama_client import BASE_URL, MemorySampler, Run, complete, installed_models, unload, warm_up

RUNS = 3
NUM_PREDICT = 128
SPREAD_LIMIT = 10.0
EMBED_MODEL = "nomic-embed-text"

# What the pass criterion covers. Load is printed but not gated: it is disk speed,
# which no prompt change can move and which would otherwise decide the verdict.
PASS_METRICS = frozenset({"TTFT", "prefill", "tok/s", "out tok"})

PASSAGE = (
    "Post-training quantisation replaces the numbers a trained model stores with a coarser grid. "
    "A weight that took sixteen bits can usually be written in four without much loss, because "
    "most of the precision in a large matrix is redundant: the direction of the vector matters "
    "far more than the last decimal place. The gain is not free. Each block of weights shares a "
    "scale, so outliers in a block stretch the grid and coarsen everything else in it, and error "
    "accumulates through the layers in a way that is hard to see one matrix at a time. In "
    "practice a four-bit model is measured, not assumed: perplexity, a handful of reasoning "
    "questions, and the tokens per second on the actual machine. On a CPU the arithmetic is "
    "memory-bound, so reading fewer bytes is often worth more than the extra work of unpacking "
    "them, which is why the same file can run two to three times faster than its eight-bit "
    "parent. On a GPU the picture is murkier, because the cores are fast enough that "
    "dequantisation becomes the bottleneck. The honest summary is that four bits buys memory "
    "and usually speed, and costs an amount of quality that has to be measured on the task you "
    "care about rather than on a leaderboard."
)

PROMPTS: tuple[tuple[str, str], ...] = (
    (
        "short-fact",
        "Name the capital of Japan and one river that runs through it. Answer in one line.",
    ),
    (
        "short-chat",
        "In one sentence, say what a local-first assistant is.",
    ),
    (
        "explain",
        "Explain in three short sentences how a local language model turns a prompt into text.",
    ),
    (
        "code",
        "This Python function returns None instead of the sum:\n\n"
        "def add(a, b):\n    a + b\n\n"
        "Say what is wrong and give the one-line fix.",
    ),
    (
        "structured",
        "List three colours as a JSON array of objects with keys name and hex. No prose.",
    ),
    (
        "long-context",
        f"{PASSAGE}\n\nSummarise the passage in two sentences.",
    ),
)

COLUMNS = (
    "prompt",
    "in tok",
    "out tok",
    "load s",
    "prefill s",
    "prefill spread",
    "TTFT s",
    "TTFT spread",
    "tok/s",
    "tok/s spread",
    "peak MB",
)
COLUMN_WIDTHS = (14, 6, 7, 6, 9, 14, 6, 11, 6, 12, 7)


@dataclass(frozen=True, slots=True)
class PromptResult:
    """Every repeat of one prompt, plus the spread that decides pass or fail."""

    name: str
    runs: tuple[Run, ...]

    @property
    def tokens_in(self) -> int:
        return round(statistics.median(run.prompt_tokens for run in self.runs))

    @property
    def tokens_out(self) -> int:
        return round(statistics.median(run.output_tokens for run in self.runs))

    @property
    def load_s(self) -> float:
        return statistics.median(run.load_s for run in self.runs)

    @property
    def prefill_s(self) -> float:
        return statistics.median(run.prefill_s for run in self.runs)

    @property
    def ttft_s(self) -> float:
        return statistics.median(run.ttft_s for run in self.runs)

    @property
    def tok_per_s(self) -> float:
        return statistics.median(run.tok_per_s for run in self.runs)

    @property
    def peak_mb(self) -> float:
        return max(run.peak_mb for run in self.runs)

    @property
    def spreads(self) -> dict[str, float]:
        return {
            "TTFT": spread([run.ttft_s for run in self.runs]),
            "prefill": spread([run.prefill_s for run in self.runs]),
            "tok/s": spread([run.tok_per_s for run in self.runs]),
            "out tok": spread([float(run.output_tokens) for run in self.runs]),
        }

    @property
    def worst_metric(self) -> tuple[str, float]:
        """The worst spread among the metrics the pass criterion covers."""
        return max(
            ((name, value) for name, value in self.spreads.items() if name in PASS_METRICS),
            key=lambda item: item[1],
        )

    @property
    def worst_spread(self) -> float:
        return self.worst_metric[1]

    @property
    def passed(self) -> bool:
        return self.worst_spread < SPREAD_LIMIT


def spread(values: Sequence[float]) -> float:
    """How far the runs ranged, as a percentage of their median."""
    if not values:
        return 0.0
    middle = statistics.median(values)
    if middle <= 0:
        return 0.0
    return (max(values) - min(values)) / middle * 100.0


def stream_once(model: str, prompt: str, predict: int, sampler: MemorySampler) -> Run:
    completion = complete(model, prompt, predict=predict, keep_alive=0, temperature=0, seed=7)
    return Run.of(completion, sampler.peak_mb)


def _row(cells: Sequence[str]) -> str:
    parts = [
        cell.ljust(width) if index == 0 else cell.rjust(width)
        for index, (cell, width) in enumerate(zip(cells, COLUMN_WIDTHS, strict=True))
    ]
    return "  ".join(parts).rstrip()


def render_table(results: Sequence[PromptResult]) -> list[str]:
    """The table the user reads: one row per prompt, medians plus the spreads."""
    header = _row(COLUMNS)
    lines = [header, "-" * len(header)]
    for result in results:
        lines.append(
            _row(
                (
                    result.name,
                    str(result.tokens_in),
                    str(result.tokens_out),
                    f"{result.load_s:.2f}",
                    f"{result.prefill_s:.2f}",
                    f"{result.spreads['prefill']:.1f}%",
                    f"{result.ttft_s:.2f}",
                    f"{result.spreads['TTFT']:.1f}%",
                    f"{result.tok_per_s:.1f}",
                    f"{result.spreads['tok/s']:.1f}%",
                    f"{result.peak_mb:.0f}",
                )
            )
        )
    return lines


def verdict(results: Sequence[PromptResult], runs: int) -> str:
    """T1's pass criterion in one line: every prompt under the spread limit."""
    worst = max(results, key=lambda result: result.worst_spread)
    summary = f"{len(results)} prompts x {runs} runs, worst spread {worst.worst_spread:.1f}%"
    if all(result.passed for result in results):
        return f"T1 pass: {summary}, under {SPREAD_LIMIT:.0f}%."
    failed = ", ".join(
        f"{result.name} ({result.worst_metric[0]} {result.worst_metric[1]:.1f}%)"
        for result in results
        if not result.passed
    )
    return f"T1 fail: {summary}, over {SPREAD_LIMIT:.0f}% for {failed}."


def measure(model: str, runs: int, predict: int) -> list[PromptResult]:
    unload(model)
    warm_up(model)
    # Unload once more, so the first measured run pays the same cold load as the rest.
    unload(model)
    samples: dict[str, list[Run]] = {name: [] for name, _ in PROMPTS}
    with MemorySampler() as sampler:
        # Round 0 is thrown away: the first cold calls of a session load the model
        # from disk more slowly than every one after them, which showed up as a
        # 30% spread on the short prompts before the warm-up round was added.
        for index in range(runs + 1):
            for name, text in PROMPTS:
                sampler.reset()
                run = stream_once(model, text, predict, sampler)
                if index:
                    samples[name].append(run)
    return [PromptResult(name=name, runs=tuple(samples[name])) for name, _ in PROMPTS]


def as_json(model: str, results: Sequence[PromptResult]) -> dict[str, Any]:
    return {
        "machine": f"{platform.processor() or platform.machine()} | {platform.system()}",
        "model": model,
        "prompts": [
            {
                "name": result.name,
                "tokens_in": result.tokens_in,
                "tokens_out": result.tokens_out,
                "load_s": round(result.load_s, 4),
                "prefill_s": round(result.prefill_s, 4),
                "ttft_s": round(result.ttft_s, 4),
                "tok_per_s": round(result.tok_per_s, 2),
                "peak_mb": round(result.peak_mb),
                "spreads": {key: round(value, 2) for key, value in result.spreads.items()},
                "runs": [
                    {
                        "tokens_in": run.prompt_tokens,
                        "tokens_out": run.output_tokens,
                        "load_s": round(run.load_s, 4),
                        "prefill_s": round(run.prefill_s, 4),
                        "ttft_s": round(run.ttft_s, 4),
                        "tok_per_s": round(run.tok_per_s, 2),
                        "total_s": round(run.total_s, 4),
                        "peak_mb": round(run.peak_mb),
                    }
                    for run in result.runs
                ],
            }
            for result in results
        ],
    }


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="T1: tokens, latency and memory per prompt.")
    parser.add_argument("--model", help="chat model to measure; defaults to the first installed")
    parser.add_argument(
        "--runs", type=int, default=RUNS, help=f"repeats per prompt (default {RUNS})"
    )
    parser.add_argument("--predict", type=int, default=NUM_PREDICT, help="max tokens per reply")
    parser.add_argument("--json", metavar="PATH", help="also write the full runs to this file")
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    args = parse_args(argv)
    if args.runs < 2:
        print("--runs must be at least 2: a spread needs two numbers.", file=sys.stderr)
        return 2
    try:
        available = installed_models()
    except (urllib.error.URLError, OSError) as error:
        print(f"Cannot reach Ollama at {BASE_URL}: {error}", file=sys.stderr)
        print("Start it with `ollama serve`, then run this again.", file=sys.stderr)
        return 1
    default_model = next((name for name in available if EMBED_MODEL not in name), None)
    model = args.model or default_model
    if model is None:
        print("No chat model installed. Try `ollama pull llama3.2:1b`.", file=sys.stderr)
        return 1
    if model not in available:
        print(f"{model}: not installed. Installed: {', '.join(available)}", file=sys.stderr)
        return 1

    print(
        f"Model: {model} | {args.runs} runs per prompt, one warm-up round, "
        f"{args.predict} tokens max"
    )
    print(f"Machine: {platform.processor() or platform.machine()} | {platform.system()}\n")
    try:
        results = measure(model, args.runs, args.predict)
    except (urllib.error.HTTPError, urllib.error.URLError, OSError) as error:
        print(f"Measurement failed: {error}", file=sys.stderr)
        return 1
    finally:
        unload(model)

    print("\n".join(render_table(results)))
    print(f"\n{verdict(results, args.runs)}")
    print("Each run is cold: the model is unloaded between runs, so TTFT includes load and")
    print("prefill. `load s` is the weights being read and `prefill s` is the prompt being")
    print("read; both are medians, and peak RAM is the highest the Ollama processes reached.")

    if args.json:
        report = as_json(model, results)
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
            handle.write("\n")
        print(f"Wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
