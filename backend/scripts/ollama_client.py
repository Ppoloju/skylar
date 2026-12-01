#!/usr/bin/env python
"""The Ollama calls and the memory probe that the benchmark scripts share.

`bench.py` measures one model's speed, `token_bench.py` (T1) asks whether the
numbers repeat, and `prompt_curve.py` (T2) asks how they grow with prompt length.
All three talk to the same local server and have to agree on what "time to first
token" means, so the transport, the timings and the memory reading live here.

Only the standard library is used, so a benchmark number never depends on an
extra package being installed.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import threading
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")


def post(path: str, payload: dict[str, Any]) -> Any:
    """POST JSON to Ollama and hand back the open response."""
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


def quantization(model: str) -> str:
    """The weight format Ollama reports for a model, such as Q4_K_M."""
    try:
        with post("/api/show", {"model": model}) as response:
            data = json.load(response)
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return "?"
    details = data.get("details") or {}
    return str(details.get("quantization_level") or "?")


def memory_mb() -> float:
    """Memory held by Ollama and its model runner right now, in MB.

    Ollama loads the weights in a child process called `llama-server`, so both
    names have to be counted. Windows is asked through PowerShell because
    `tasklist` does not print the number; elsewhere `ps` is used.
    """
    if platform.system() == "Windows":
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
        lines = result.stdout.strip().splitlines()
        return float(lines[-1].strip()) if lines and lines[-1].strip().isdigit() else 0.0
    try:
        result = subprocess.run(
            ["ps", "-eo", "rss=,comm="], capture_output=True, text=True, check=False
        )
    except OSError:
        return 0.0
    total = 0
    for line in result.stdout.splitlines():
        rss, _, command = line.strip().partition(" ")
        name = command.rsplit("/", 1)[-1]
        if rss.isdigit() and (name.startswith("ollama") or name.startswith("llama-server")):
            total += int(rss)
    return total / 1024


class MemorySampler:
    """Poll model memory in the background and keep the peak.

    Other models may still be loaded, so `growth_mb` is how much this run added
    on top of the reading taken when the sampler was entered.
    """

    def __init__(self, interval: float = 0.2) -> None:
        self.baseline_mb = 0.0
        self.peak_mb = 0.0
        self._interval = interval
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)

    @property
    def growth_mb(self) -> float:
        return max(0.0, self.peak_mb - self.baseline_mb)

    def reset(self) -> None:
        """Start a fresh peak at the memory the model holds right now."""
        self.peak_mb = memory_mb()

    def _loop(self) -> None:
        while not self._stop.is_set():
            self.peak_mb = max(self.peak_mb, memory_mb())
            self._stop.wait(self._interval)

    def __enter__(self) -> MemorySampler:
        self.baseline_mb = memory_mb()
        self.peak_mb = self.baseline_mb
        self._thread.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._stop.set()
        self._thread.join(timeout=2)


@dataclass(frozen=True, slots=True)
class Completion:
    """One streamed answer, with the timings the server reported for it."""

    prompt_tokens: int
    output_tokens: int
    ttft_s: float
    tok_per_s: float
    total_s: float
    load_s: float
    prefill_s: float


@dataclass(frozen=True, slots=True)
class Run(Completion):
    """One completion plus the peak memory the machine reached while it ran."""

    peak_mb: float

    @classmethod
    def of(cls, completion: Completion, peak_mb: float) -> Run:
        return cls(**asdict(completion), peak_mb=peak_mb)


def complete(
    model: str,
    prompt: str,
    *,
    predict: int,
    keep_alive: str | int = "5m",
    temperature: float = 0.2,
    seed: int | None = None,
) -> Completion:
    """Stream one answer and time it.

    `ttft_s` is measured from the request, so it includes the model load and the
    prefill. Both are also reported on their own in `load_s` and `prefill_s`,
    which is what makes it possible to see which of the two a change moved.
    """
    options: dict[str, Any] = {"temperature": temperature, "num_predict": predict}
    if seed is not None:
        options["seed"] = seed
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "keep_alive": keep_alive,
        "options": options,
    }
    started = time.perf_counter()
    first_token: float | None = None
    final: dict[str, Any] = {}
    with post("/api/chat", payload) as response:
        for raw in response:
            chunk = json.loads(raw)
            if chunk.get("message", {}).get("content") and first_token is None:
                first_token = time.perf_counter() - started
            if chunk.get("done"):
                final = chunk
    total = time.perf_counter() - started
    output = int(final.get("eval_count", 0) or 0)
    eval_ns = float(final.get("eval_duration", 0) or 1)
    return Completion(
        prompt_tokens=int(final.get("prompt_eval_count", 0) or 0),
        output_tokens=output,
        ttft_s=first_token if first_token is not None else total,
        tok_per_s=output / (eval_ns / 1e9) if output else 0.0,
        total_s=total,
        load_s=float(final.get("load_duration", 0) or 0) / 1e9,
        prefill_s=float(final.get("prompt_eval_duration", 0) or 0) / 1e9,
    )


def unload(model: str) -> None:
    """Ask Ollama to free a model before the next one is loaded.

    This machine has 16 GB, so keeping two large models resident at once makes
    Ollama answer with a 500 error. One model at a time keeps the numbers clean,
    and it is also how a repeat is made cold instead of served from the cache.
    """
    try:
        with post("/api/generate", {"model": model, "keep_alive": 0}):
            pass
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return


def warm_up(model: str) -> None:
    with post(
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
