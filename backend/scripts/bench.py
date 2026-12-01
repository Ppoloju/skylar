#!/usr/bin/env python
"""Measure the local Ollama models on this machine so the router can pick defaults.

    uv run python scripts/bench.py                     # all installed chat models
    uv run python scripts/bench.py gemma3n qwen2.5-coder:7b

For each model it reports time to first token, generation speed, total time and
the highest memory the Ollama processes reached. Embeddings are measured too when
an embedding model is installed. Nothing leaves the machine.

The Ollama calls and the memory probe live in `ollama_client.py`, shared with
`token_bench.py` (T1) and `prompt_curve.py` (T2), so all three mean the same thing
by "time to first token". Only the standard library is used.
"""

from __future__ import annotations

import json
import os
import platform
import statistics
import sys
import time
import urllib.error

from ollama_client import (
    BASE_URL,
    Completion,
    MemorySampler,
    complete,
    installed_models,
    post,
    unload,
    warm_up,
)

PROMPT = "Explain in three short sentences how a local language model turns a prompt into text."
NUM_PREDICT = 160
RUNS = 2
EMBED_MODEL = "nomic-embed-text"


def stream_once(model: str) -> Completion:
    """One streamed completion: time to first token, tokens/sec, total seconds."""
    return complete(model, PROMPT, predict=NUM_PREDICT, keep_alive="5m", temperature=0.2)


def benchmark_chat(model: str) -> dict[str, float]:
    warm_up(model)
    samples: list[Completion] = []
    with MemorySampler() as sampler:
        for _ in range(RUNS):
            samples.append(stream_once(model))
    return {
        "ttft_s": statistics.median(s.ttft_s for s in samples),
        "tok_per_s": statistics.median(s.tok_per_s for s in samples),
        "total_s": statistics.median(s.total_s for s in samples),
        "added_mb": sampler.growth_mb,
    }


def benchmark_memory(model: str) -> dict[str, float]:
    """How much memory this model adds when it is actually generating."""
    unload(model)
    with MemorySampler() as sampler:
        warm_up(model)
        stream_once(model)
    return {"added_mb": sampler.growth_mb}


def benchmark_embeddings(model: str) -> dict[str, float] | None:
    texts = [
        f"SKYLAR memory note number {index} about local-first assistants." for index in range(20)
    ]
    try:
        # An embedding model has no chat endpoint, so no warm-up call here.
        started = time.perf_counter()
        with post("/api/embed", {"model": model, "input": texts}):
            pass
        elapsed = time.perf_counter() - started
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return None
    return {
        "embeddings": float(len(texts)),
        "per_second": len(texts) / elapsed,
        "total_s": elapsed,
    }


def main(argv: list[str]) -> int:
    try:
        available = installed_models()
    except (urllib.error.URLError, OSError) as error:
        print(f"Cannot reach Ollama at {BASE_URL}: {error}", file=sys.stderr)
        print("Start it with `ollama serve`, then run this again.", file=sys.stderr)
        return 1
    if not available:
        print("No models installed. Try `ollama pull llama3.2:1b`.", file=sys.stderr)
        return 1

    models = argv or [name for name in available if EMBED_MODEL not in name]
    print(f"Machine: {platform.processor() or platform.machine()} | {platform.system()}")
    print(f"Prompt: {NUM_PREDICT} tokens max, {RUNS} runs, median reported\n")
    memory_only = os.environ.get("BENCH_MEMORY_ONLY") == "1"
    results: dict[str, dict[str, float]] = {}
    for model in models:
        if model not in available:
            print(f"{model}: not installed, skipping")
            continue
        print(f"{model} ...", flush=True)
        unload(model)
        if memory_only:
            try:
                results[model] = benchmark_memory(model)
                print(f"  +{results[model]['added_mb']:.0f} MB with the model loaded")
            except (urllib.error.HTTPError, urllib.error.URLError, OSError) as error:
                print(f"  failed: {error}")
            finally:
                unload(model)
            continue
        try:
            results[model] = benchmark_chat(model)
        except (urllib.error.HTTPError, urllib.error.URLError, OSError) as error:
            print(f"  failed: {error}")
            continue
        finally:
            unload(model)
        row = results[model]
        print(
            f"  first token {row['ttft_s']:.2f}s | {row['tok_per_s']:.1f} tok/s | "
            f"{row['total_s']:.2f}s total | +{row['added_mb']:.0f} MB"
        )

    embed_model = next((name for name in available if EMBED_MODEL in name), None)
    embedding = benchmark_embeddings(embed_model) if embed_model else None
    if embedding and embed_model:
        print(f"{embed_model} embeddings: {embedding['per_second']:.1f}/s")
        results[f"{embed_model} (embeddings)"] = embedding

    print("\nJSON:")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
