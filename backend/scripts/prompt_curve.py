#!/usr/bin/env python
"""T2: how the cost of a prompt grows with its length, on this CPU.

`modules/sentinelmind/research.md` section 41 asks for the baseline curve before any token saving is
claimed: a 3B and a 7B model at four bits, prompts of about 300, 1,000 and 2,000
tokens, and the point where the cost stops rising in proportion to length (the
knee). A single number cannot say that, so every point is recorded.

    uv run python scripts/prompt_curve.py
    uv run python scripts/prompt_curve.py --models llama3.2:3b qwen2.5-coder:7b --runs 3
    uv run python scripts/prompt_curve.py --json data/t2_curve.json

Lengths are hit by scaling one fixed filler passage. A calibration call per model
measures its tokens per word first, so the three points land on the requested
lengths instead of wherever a guess put them, and the token count in the table is
the one the model actually read.

Every run is cold (`keep_alive: 0`). A shorter prompt's prefix would otherwise
stay in the KV cache and make the next longer one look cheaper than it is. Load
and prefill are recorded apart, so the curve is prefill against length and not
disk speed against length. The Ollama calls are shared with `bench.py` and
`token_bench.py` through `ollama_client.py`.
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

from ollama_client import (
    MemorySampler,
    Run,
    complete,
    installed_models,
    quantization,
    unload,
    warm_up,
)

DEFAULT_MODELS = ("llama3.2:3b", "qwen2.5-coder:7b")
LENGTHS = (300, 1000, 2000)
RUNS = 2
NUM_PREDICT = 32
CALIBRATION_WORDS = 900
# A rate this far above the shortest prompt's is the bend worth naming.
KNEE_RATIO = 1.25

INSTRUCTION = "Summarise the text above in one sentence."

FILLER = (
    "A prompt is read in one pass, and every token in it has to be attended to before the "
    "first reply token appears. The cost of that pass grows with the number of tokens, but "
    "not always in proportion, because attention compares every token with every other token "
    "and a longer prompt adds work in two places at once. On a CPU the arithmetic is small "
    "enough that memory bandwidth usually decides the outcome, and a matrix that no longer "
    "fits in the cache has to be read from main memory instead. That is why the curve is "
    "measured rather than trusted: the point where it bends depends on the machine, the model "
    "and the quantisation. A short prompt spends most of its time on the weights; a long one "
    "spends a growing share on the keys and values it has to hold. The same reasoning explains "
    "why cutting a prompt in half rarely halves the wait, since the fixed cost of loading the "
    "weights is paid either way, and why the second thousand tokens usually cost more than the "
    "first."
)

COLUMNS = (
    "model",
    "quant",
    "asked",
    "in tok",
    "load s",
    "prefill s",
    "TTFT s",
    "ms/1k",
    "tok/s",
    "peak MB",
)
COLUMN_WIDTHS = (18, 9, 6, 7, 7, 9, 7, 7, 7, 8)


def filler_words(count: int) -> str:
    """The filler passage cut to exactly `count` words."""
    words = FILLER.split()
    return " ".join((words * (count // len(words) + 1))[:count])


def prompt_for(words: int) -> str:
    """A prompt of `words` words: filler, then the instruction to answer."""
    instruction = INSTRUCTION.split()
    body = filler_words(max(1, words - len(instruction)))
    return " ".join([*body.split(), *instruction])


def tokens_per_word(model: str) -> float:
    """Measure the model's own token count for a known number of words."""
    completion = complete(
        model,
        prompt_for(CALIBRATION_WORDS),
        predict=1,
        keep_alive=0,
        temperature=0,
        seed=7,
    )
    if not completion.prompt_tokens:
        # A tokeniser runs near 1.3 tokens per English word; this only keeps the
        # script usable when the server reports nothing.
        return 1.3
    return completion.prompt_tokens / CALIBRATION_WORDS


@dataclass(frozen=True, slots=True)
class Point:
    """One prompt length on one model, after the repeats are reduced to medians."""

    model: str
    quantisation: str
    asked: int
    tokens_in: int
    tokens_out: int
    load_s: float
    prefill_s: float
    ttft_s: float
    tok_per_s: float
    peak_mb: float

    @property
    def ms_per_1k(self) -> float:
        """Prefill cost per 1,000 prompt tokens: the curve's slope."""
        return self.prefill_s / self.tokens_in * 1_000_000 if self.tokens_in else 0.0


def _row(cells: Sequence[str]) -> str:
    parts = [
        cell.ljust(width) if index == 0 else cell.rjust(width)
        for index, (cell, width) in enumerate(zip(cells, COLUMN_WIDTHS, strict=True))
    ]
    return "  ".join(parts).rstrip()


def render_table(points: Sequence[Point]) -> list[str]:
    """One row per model and length, medians, so the three points can be read down."""
    header = _row(COLUMNS)
    lines = [header, "-" * len(header)]
    for point in points:
        lines.append(
            _row(
                (
                    point.model,
                    point.quantisation,
                    str(point.asked),
                    str(point.tokens_in),
                    f"{point.load_s:.2f}",
                    f"{point.prefill_s:.2f}",
                    f"{point.ttft_s:.2f}",
                    f"{point.ms_per_1k:.2f}",
                    f"{point.tok_per_s:.1f}",
                    f"{point.peak_mb:.0f}",
                )
            )
        )
    return lines


def knee(points: Sequence[Point]) -> Point | None:
    """The first length where prefill per 1k tokens is well above the shortest one's."""
    ordered = sorted(points, key=lambda point: point.tokens_in)
    if len(ordered) < 2 or ordered[0].ms_per_1k <= 0:
        return None
    base = ordered[0].ms_per_1k
    for point in ordered[1:]:
        if point.ms_per_1k >= base * KNEE_RATIO:
            return point
    return None


def curve_line(points: Sequence[Point]) -> str:
    """One model's curve in a line: the three points, their growth and the bend."""
    ordered = sorted(points, key=lambda point: point.tokens_in)
    first, last = ordered[0], ordered[-1]
    token_growth = last.tokens_in / first.tokens_in if first.tokens_in else 0.0
    prefill_growth = last.prefill_s / first.prefill_s if first.prefill_s else 0.0
    seconds = " -> ".join(f"{point.prefill_s:.2f}s" for point in ordered)
    per_k = " -> ".join(f"{point.ms_per_1k:.2f}" for point in ordered)
    tokens = " -> ".join(f"{point.tokens_in:,}" for point in ordered)
    bend = knee(ordered)
    if bend is None:
        limit = round((KNEE_RATIO - 1) * 100)
        where = f"no knee: cost per 1k tokens within {limit}% of the shortest"
    else:
        above = (bend.ms_per_1k / first.ms_per_1k - 1) * 100
        where = (
            f"knee at {bend.tokens_in:,} tokens, {above:.0f}% above the "
            f"{first.tokens_in:,}-token rate"
        )
    return (
        f"{first.model}: prefill {seconds} for {tokens} tokens "
        f"({per_k} ms per 1k); tokens x{token_growth:.1f}, prefill x{prefill_growth:.1f}; {where}"
    )


def measure(model: str, runs: int, lengths: Sequence[int]) -> tuple[float, list[Point]]:
    """Calibrate, then measure every length `runs` times, all of them cold."""
    unload(model)
    warm_up(model)
    unload(model)
    ratio = tokens_per_word(model)
    quantisation = quantization(model)
    words = {length: round(length / ratio) for length in lengths}
    samples: dict[int, list[Run]] = {length: [] for length in lengths}
    with MemorySampler() as sampler:
        # Round 0 is thrown away: the first cold calls of a session read the
        # weights from disk more slowly than every one after them.
        for index in range(runs + 1):
            for length in lengths:
                sampler.reset()
                completion = complete(
                    model,
                    prompt_for(words[length]),
                    predict=NUM_PREDICT,
                    keep_alive=0,
                    temperature=0,
                    seed=7,
                )
                if index:
                    samples[length].append(Run.of(completion, sampler.peak_mb))
    points = []
    for length in lengths:
        repeats = samples[length]
        points.append(
            Point(
                model=model,
                quantisation=quantisation,
                asked=length,
                tokens_in=round(statistics.median(run.prompt_tokens for run in repeats)),
                tokens_out=round(statistics.median(run.output_tokens for run in repeats)),
                load_s=statistics.median(run.load_s for run in repeats),
                prefill_s=statistics.median(run.prefill_s for run in repeats),
                ttft_s=statistics.median(run.ttft_s for run in repeats),
                tok_per_s=statistics.median(run.tok_per_s for run in repeats),
                peak_mb=max(run.peak_mb for run in repeats),
            )
        )
    return ratio, points


def as_json(
    models: Sequence[str], ratios: dict[str, float], points: Sequence[Point]
) -> dict[str, Any]:
    return {
        "machine": f"{platform.processor() or platform.machine()} | {platform.system()}",
        "models": {
            model: {
                "tokens_per_word": ratios[model],
                "points": [
                    {
                        "asked": point.asked,
                        "tokens_in": point.tokens_in,
                        "tokens_out": point.tokens_out,
                        "load_s": round(point.load_s, 4),
                        "prefill_s": round(point.prefill_s, 4),
                        "ttft_s": round(point.ttft_s, 4),
                        "ms_per_1k": round(point.ms_per_1k, 2),
                        "tok_per_s": round(point.tok_per_s, 2),
                        "peak_mb": round(point.peak_mb),
                        "quantisation": point.quantisation,
                    }
                    for point in points
                    if point.model == model
                ],
            }
            for model in models
            if model in ratios
        },
    }


def write_curve(
    path: str, models: Sequence[str], ratios: dict[str, float], points: Sequence[Point]
) -> None:
    """Write the curve to `path`, leaving out the models not measured yet."""
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(as_json(models, ratios, points), handle, indent=2)
        handle.write("\n")


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="T2: prefill and TTFT against prompt length.")
    parser.add_argument(
        "--models",
        nargs="+",
        help=f"models to measure (default {' '.join(DEFAULT_MODELS)})",
    )
    parser.add_argument(
        "--lengths",
        nargs="+",
        type=int,
        default=list(LENGTHS),
        help=f"prompt lengths in tokens (default {' '.join(str(length) for length in LENGTHS)})",
    )
    parser.add_argument(
        "--runs", type=int, default=RUNS, help=f"repeats per point (default {RUNS})"
    )
    parser.add_argument("--predict", type=int, default=NUM_PREDICT, help="max tokens per reply")
    parser.add_argument("--json", metavar="PATH", help="also write the curve to this file")
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    args = parse_args(argv)
    if args.runs < 2:
        print("--runs must be at least 2: a median needs two numbers.", file=sys.stderr)
        return 2
    try:
        available = installed_models()
    except (urllib.error.URLError, OSError) as error:
        print(f"Cannot reach Ollama at http://127.0.0.1:11434: {error}", file=sys.stderr)
        print("Start it with `ollama serve`, then run this again.", file=sys.stderr)
        return 1
    models = args.models or list(DEFAULT_MODELS)
    missing = [model for model in models if model not in available]
    if missing:
        print(f"Not installed: {', '.join(missing)}", file=sys.stderr)
        print(f"Installed: {', '.join(available)}", file=sys.stderr)
        return 1

    lengths = sorted(args.lengths)
    print(
        f"Models: {', '.join(models)} | lengths {', '.join(str(n) for n in lengths)} tokens | "
        f"{args.runs} runs per point, one warm-up round, {args.predict} tokens max"
    )
    print(f"Machine: {platform.processor() or platform.machine()} | {platform.system()}\n")
    points: list[Point] = []
    ratios: dict[str, float] = {}
    try:
        for model in models:
            print(f"{model} ...", flush=True)
            ratio, measured = measure(model, args.runs, lengths)
            ratios[model] = round(ratio, 3)
            points.extend(measured)
            print(f"  measured, {ratio:.2f} tokens per word", flush=True)
            if args.json:
                # Written per model: a session that is cut short still keeps the
                # models it finished, so the rest can be run on their own.
                write_curve(args.json, models, ratios, points)
    except (urllib.error.HTTPError, urllib.error.URLError, OSError) as error:
        print(f"Measurement failed: {error}", file=sys.stderr)
        return 1
    finally:
        for model in models:
            unload(model)

    print("\n".join(render_table(points)))
    print("\nCurve:")
    for model in models:
        print(f"  {curve_line([point for point in points if point.model == model])}")
    print("\nms/1k is prefill time per 1,000 prompt tokens, so a flat column means the cost")
    print("is proportional to length and a rising one means longer prompts cost more per")
    print("token. `load s` is the weights being read and is not part of prefill.")

    if args.json:
        write_curve(args.json, models, ratios, points)
        print(f"Wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
