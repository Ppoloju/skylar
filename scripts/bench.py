#!/usr/bin/env python
"""Measure the local Ollama models on this machine so the router can pick defaults.

    uv run python scripts/bench.py                     # all installed chat models
    uv run python scripts/bench.py gemma3n qwen2.5-coder:7b

For each model it reports time to first token, generation speed, total time and
the highest memory the Ollama processes reached. Embeddings are measured too when
an embedding model is installed. Nothing leaves the machine.

Only the standard library is used, so the numbers do not depend on extra packages.
"""

from __future__ import annotations

import json
import os
import platform
import statistics
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from typing import Any

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
PROMPT = "Explain in three short sentences how a local language model turns a prompt into text."
NUM_PREDICT = 160
RUNS = 2
EMBED_MODEL = "nomic-embed-text"


def _post(path: str, payload: dict[str, Any]) -> Any:
    request = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(request, timeout=600)


def installed_models() -> list[str]:
    with urllib.request.urlopen(f"{BASE_URL}/api/tags", timeout=30) as response:
        data = json.load(response)
    return [model["name"] for model in data.get("models", [])]


def ollama_memory_mb() -> float:
    """Memory held by the model right now, in MB (Windows only).

    Ollama loads the weights in a child process called `llama-server`, so both
    names have to be counted. `tasklist` prints nothing useful here, so this asks
    PowerShell instead.
    """
    if platform.system() != "Windows":
        return 0.0
    script = (
        "[int]([math]::Round(((Get-Process -Name ollama*,llama-server* "
        "-ErrorAction SilentlyContinue | Measure-Object -Property WorkingSet64 "
        "-Sum).Sum) / 1MB))"
    )
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return 0.0
    text = result.stdout.strip().splitlines()[-1].strip() if result.stdout.strip() else ""
    return float(text) if text.isdigit() else 0.0


class MemorySampler:
    """Poll model memory in the background and keep the peak.

    Other models may still be loaded, so what matters is how much this run added.
    """

    def __init__(self) -> None:
        self.baseline_mb = 0.0
        self.peak_mb = 0.0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)

    @property
    def growth_mb(self) -> float:
        return max(0.0, self.peak_mb - self.baseline_mb)

    def _loop(self) -> None:
        while not self._stop.is_set():
            self.peak_mb = max(self.peak_mb, ollama_memory_mb())
            self._stop.wait(0.2)

    def __enter__(self) -> MemorySampler:
        self.baseline_mb = ollama_memory_mb()
        self.peak_mb = self.baseline_mb
        self._thread.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._stop.set()
        self._thread.join(timeout=2)


def stream_once(model: str) -> dict[str, float]:
    """One streamed completion: time to first token, tokens/sec, total seconds."""
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT}],
        "stream": True,
        "keep_alive": "5m",
        "options": {"temperature": 0.2, "num_predict": NUM_PREDICT},
    }
    started = time.perf_counter()
    first_token: float | None = None
    final: dict[str, Any] = {}
    with _post("/api/chat", payload) as response:
        for raw in response:
            chunk = json.loads(raw)
            if chunk.get("message", {}).get("content") and first_token is None:
                first_token = time.perf_counter() - started
            if chunk.get("done"):
                final = chunk
    total = time.perf_counter() - started
    eval_count = float(final.get("eval_count", 0))
    eval_ns = float(final.get("eval_duration", 1))
    return {
        "ttft_s": first_token if first_token is not None else total,
        "tok_per_s": eval_count / (eval_ns / 1e9) if eval_count else 0.0,
        "total_s": total,
        "tokens": eval_count,
    }


def unload(model: str) -> None:
    """Ask Ollama to free a model before the next one is loaded.

    This machine has 16 GB, so keeping two large models resident at once makes
    Ollama answer with a 500 error. One model at a time keeps the numbers clean.
    """
    try:
        with _post("/api/generate", {"model": model, "keep_alive": 0}):
            pass
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return


def warm_up(model: str) -> None:
    with _post(
        "/api/chat",
        {
            "model": model,
            "messages": [{"role": "user", "content": "hi"}],
            "stream": False,
            "keep_alive": "5m",
            "options": {"num_predict": 1},
        },
    ):
        pass


def benchmark_chat(model: str) -> dict[str, float]:
    warm_up(model)
    samples: list[dict[str, float]] = []
    with MemorySampler() as sampler:
        for _ in range(RUNS):
            samples.append(stream_once(model))
    return {
        "ttft_s": statistics.median(s["ttft_s"] for s in samples),
        "tok_per_s": statistics.median(s["tok_per_s"] for s in samples),
        "total_s": statistics.median(s["total_s"] for s in samples),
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
        with _post("/api/embed", {"model": model, "input": texts}):
            pass
        elapsed = time.perf_counter() - started
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return None
    return {"embeddings": float(len(texts)), "per_second": len(texts) / elapsed, "total_s": elapsed}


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
