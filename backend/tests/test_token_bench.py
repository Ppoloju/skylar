"""T1's harness: the fixed prompt set and the spread verdict, without a model."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
# The script imports the helpers it shares with bench.py from its own folder,
# which is on the path when it runs as a script but not when a test loads it.
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("token_bench", SCRIPTS / "token_bench.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # A module must be registered before it runs, or its dataclasses cannot be built.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _result(module: ModuleType, ttfts: list[float]) -> Any:
    runs = tuple(
        module.Run(
            prompt_tokens=20,
            output_tokens=40,
            ttft_s=ttft,
            tok_per_s=10.0,
            total_s=4.0,
            peak_mb=3900.0,
            load_s=1.0,
            prefill_s=0.5,
        )
        for ttft in ttfts
    )
    return module.PromptResult(name="probe", runs=runs)


def test_the_prompt_set_is_fixed_and_covers_short_and_long() -> None:
    prompts = _script().PROMPTS
    names = [name for name, _ in prompts]

    assert len(prompts) >= 5
    assert len(set(names)) == len(names)
    assert all(text.strip() for _, text in prompts)
    assert max(len(text) for _, text in prompts) > 4 * min(len(text) for _, text in prompts)


def test_spread_is_the_range_over_the_median() -> None:
    module = _script()

    assert module.spread([2.0, 2.0, 2.0]) == 0.0
    assert round(module.spread([1.0, 1.2]), 2) == 18.18
    assert module.spread([]) == 0.0


def test_a_steady_prompt_passes_and_a_jumpy_one_fails() -> None:
    module = _script()

    assert _result(module, [2.0, 2.1, 1.95]).passed
    assert not _result(module, [2.0, 3.0, 2.0]).passed
    assert round(_result(module, [2.0, 3.0, 2.0]).spreads["TTFT"], 2) == 50.0


def test_load_and_prefill_are_reported_apart_from_ttft() -> None:
    module = _script()
    result = _result(module, [3.0, 3.0])

    assert result.load_s == 1.0
    assert result.prefill_s == 0.5
    header = module.render_table([result])[0].split()
    assert "load" in header and "prefill" in header
    row = module.render_table([result])[2].split()
    assert "1.00" in row and "0.50" in row


def test_the_table_names_every_prompt_and_the_verdict_says_which_failed() -> None:
    module = _script()
    steady = _result(module, [2.0, 2.0, 2.0])
    jumpy = _result(module, [2.0, 3.0, 2.0])

    table = module.render_table([steady])
    assert table[0].split()[:2] == ["prompt", "in"]
    assert "probe" in table[2]

    assert module.verdict([steady], 3).startswith("T1 pass")
    failed = module.verdict([steady, jumpy], 3)
    assert failed.startswith("T1 fail") and "probe" in failed
