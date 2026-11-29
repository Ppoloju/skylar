"""Phase 3.11: prompts are versioned files, and a prompt name cannot be a path."""

from __future__ import annotations

from pathlib import Path

import pytest

from core.errors import ConfigError
from core.prompts import PROMPTS_DIR, load_prompt


def test_the_chat_prompt_is_a_file_not_a_string() -> None:
    prompt = load_prompt("chat")

    assert prompt.startswith("You are SKYLAR")
    assert "<untrusted>" in prompt
    assert PROMPTS_DIR.is_dir()


def test_a_version_can_be_chosen(tmp_path: Path) -> None:
    (tmp_path / "greet.v1.md").write_text("one", encoding="utf-8")
    (tmp_path / "greet.v2.md").write_text("two", encoding="utf-8")

    assert load_prompt("greet", 2, directory=tmp_path) == "two"


def test_a_missing_version_names_the_file_and_the_choices(tmp_path: Path) -> None:
    (tmp_path / "greet.v1.md").write_text("one", encoding="utf-8")

    with pytest.raises(ConfigError) as caught:
        load_prompt("greet", 3, directory=tmp_path)

    message = str(caught.value)
    assert "greet.v3.md" in message
    assert "greet.v1.md" in message


@pytest.mark.parametrize("name", ["../chat", "Chat", "chat.v1", "", "chat/other", ".hidden"])
def test_a_prompt_name_can_never_be_a_path(name: str) -> None:
    with pytest.raises(ConfigError):
        load_prompt(name)


def test_a_version_below_one_is_refused() -> None:
    with pytest.raises(ConfigError):
        load_prompt("chat", 0)


def test_an_empty_prompt_file_is_refused(tmp_path: Path) -> None:
    (tmp_path / "blank.v1.md").write_text("   \n", encoding="utf-8")

    with pytest.raises(ConfigError):
        load_prompt("blank", directory=tmp_path)
