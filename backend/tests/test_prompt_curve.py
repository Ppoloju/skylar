"""T2's curve: the prompt lengths, the knee and the table, without a model."""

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
    spec = importlib.util.spec_from_file_location("prompt_curve", SCRIPTS / "prompt_curve.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # A module must be registered before it runs, or its dataclasses cannot be built.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _point(module: ModuleType, tokens: int, prefill: float, model: str = "probe") -> Any:
    return module.Point(
        model=model,
        quantisation="Q4_K_M",
        asked=tokens,
        tokens_in=tokens,
        tokens_out=20,
        load_s=1.0,
        prefill_s=prefill,
        ttft_s=1.5 + prefill,
        tok_per_s=12.0,
        peak_mb=4200.0,
    )


def test_the_lengths_and_models_are_the_ones_the_plan_asks_for() -> None:
    module = _script()

    assert module.LENGTHS == (300, 1000, 2000)
    assert len(module.DEFAULT_MODELS) == 2
    assert any("3b" in model for model in module.DEFAULT_MODELS)
    assert any("7b" in model for model in module.DEFAULT_MODELS)


def test_a_prompt_has_exactly_the_words_asked_for() -> None:
    module = _script()

    for words in (300, 1000, 2000):
        text = module.prompt_for(words)
        assert len(text.split()) == words
        assert text.endswith(module.INSTRUCTION)
    assert len(module.prompt_for(2000)) > len(module.prompt_for(300))


def test_a_flat_rate_has_no_knee_and_a_rising_one_does() -> None:
    module = _script()
    # Same prefill per 1k tokens at every length, then 40% more at the middle point.
    flat = [_point(module, 300, 0.30), _point(module, 1000, 1.00), _point(module, 2000, 2.00)]
    rising = [_point(module, 300, 0.30), _point(module, 1000, 1.40), _point(module, 2000, 3.20)]

    assert module.knee(flat) is None
    assert module.knee(rising) is not None
    assert module.knee(rising).tokens_in == 1000
    assert "no knee" in module.curve_line(flat)
    assert "knee at 1,000 tokens" in module.curve_line(rising)


def test_the_table_shows_every_point_with_its_quantisation() -> None:
    module = _script()
    points = [_point(module, 300, 0.30), _point(module, 1000, 1.00)]

    table = module.render_table(points)
    assert table[0].split()[:2] == ["model", "quant"]
    assert len(table) == 2 + len(points)
    assert "Q4_K_M" in table[2]
    assert round(points[0].ms_per_1k) == 1000
