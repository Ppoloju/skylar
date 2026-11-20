"""Phase 2B: `.env` loading, and empty values falling back to safe defaults."""

from pathlib import Path

import pytest

from skylar_api.settings import Settings, load_env_file


def test_env_file_is_loaded(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("SKYLAR_PROVIDER", raising=False)
    env = tmp_path / ".env"
    env.write_text('export SKYLAR_PROVIDER="fake"\n# a comment\n\n', encoding="utf-8")

    load_env_file(env)

    assert Settings.from_env().provider == "fake"


def test_real_environment_wins_over_the_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("SKYLAR_PROVIDER", "ollama")
    env = tmp_path / ".env"
    env.write_text("SKYLAR_PROVIDER=fake\n", encoding="utf-8")

    load_env_file(env)

    assert Settings.from_env().provider == "ollama"


def test_blank_values_fall_back_to_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    # Copying .env.example leaves these names empty, which must not mean "this folder".
    monkeypatch.setenv("SKYLAR_DATABASE", "")
    monkeypatch.setenv("OLLAMA_BASE_URL", "")
    monkeypatch.setenv("OLLAMA_MODEL", "")

    settings = Settings.from_env()

    assert settings.database_path.name == "skylar.db"
    assert settings.ollama_url == "http://127.0.0.1:11434"
    assert settings.model == "llama3.2:1b"


def test_missing_env_file_is_ignored(tmp_path: Path) -> None:
    load_env_file(tmp_path / "absent.env")
