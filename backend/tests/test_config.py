"""Phase 3.1: settings are typed, validated, and fail with a message you can act on."""

from pathlib import Path

import pytest
from pydantic import ValidationError as PydanticValidationError

from core.config import Settings, load_env_file
from core.errors import ConfigError


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point `.env` loading at an empty folder so the developer's file never leaks in."""
    monkeypatch.setattr("core.config.PROJECT_ROOT", tmp_path)
    return tmp_path


def test_defaults_are_local_and_free(project: Path) -> None:
    settings = Settings.from_env(env={})

    assert settings.provider == "ollama"
    assert settings.model == "llama3.2:1b"
    assert settings.llm_mode == "local-only"
    assert settings.monthly_cloud_budget == 0
    assert settings.database_path.name == "skylar.db"


def test_environment_values_are_read(project: Path) -> None:
    settings = Settings.from_env(
        env={
            "SKYLAR_PROVIDER": "fake",
            "OLLAMA_MODEL": "tiny",
            "OLLAMA_BASE_URL": "http://127.0.0.1:9999/",
            "LLM_MODE": "cloud",
            "MONTHLY_CLOUD_BUDGET": "12.5",
            "SKYLAR_DATABASE": "C:/data/other.db",
            "WORKSPACE_DIR": "C:/work",
            "SEARXNG_URL": "http://127.0.0.1:8080",
        }
    )

    assert settings.provider == "fake"
    assert settings.model == "tiny"
    # A trailing slash is removed once, so providers never build `//api/chat`.
    assert settings.ollama_url == "http://127.0.0.1:9999"
    assert settings.llm_mode == "cloud"
    assert settings.monthly_cloud_budget == 12.5
    assert settings.database_path == Path("C:/data/other.db")
    assert settings.workspace_dir == Path("C:/work")
    assert settings.searxng_url == "http://127.0.0.1:8080"


def test_the_command_allow_list_is_a_setting(project: Path) -> None:
    default = Settings.from_env(env={})

    assert default.tool_command_allowlist == ("git", "python", "python3", "pytest", "uv")

    tuned = Settings.from_env(env={"TOOL_COMMAND_ALLOWLIST": " Git , uv,,git"})

    # A name is compared lowercase, blanks and repeats are dropped.
    assert tuned.tool_command_allowlist == ("git", "uv")


@pytest.mark.parametrize(
    "value",
    ["/usr/bin/git", "C:\\Tools\\git.exe", "git --version", "git; rm -rf /", " , "],
)
def test_a_command_allow_list_entry_must_be_a_program_name(project: Path, value: str) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"TOOL_COMMAND_ALLOWLIST": value})

    # The message names the variable a person can fix, not a field name.
    assert "TOOL_COMMAND_ALLOWLIST" in str(caught.value)


def test_the_first_token_allowance_covers_a_cold_model_load(project: Path) -> None:
    assert Settings.from_env(env={}).first_token_timeout_s == 300

    tuned = Settings.from_env(env={"LLM_FIRST_TOKEN_TIMEOUT_S": "90"})
    assert tuned.first_token_timeout_s == 90


def test_env_file_is_loaded(project: Path) -> None:
    (project / ".env").write_text(
        'export SKYLAR_PROVIDER="fake"\n# a comment\n\n', encoding="utf-8"
    )

    assert Settings.from_env(env={}).provider == "fake"


def test_real_environment_wins_over_the_file(project: Path) -> None:
    (project / ".env").write_text("SKYLAR_PROVIDER=fake\n", encoding="utf-8")
    env = {"SKYLAR_PROVIDER": "ollama"}

    load_env_file(project / ".env", env=env)

    assert env["SKYLAR_PROVIDER"] == "ollama"
    assert Settings.from_env(env=env).provider == "ollama"


def test_blank_values_fall_back_to_defaults(project: Path) -> None:
    # Copying .env.example leaves these names empty, which must not mean "this folder".
    settings = Settings.from_env(
        env={"SKYLAR_DATABASE": "", "OLLAMA_BASE_URL": "", "OLLAMA_MODEL": ""}
    )

    assert settings.database_path.name == "skylar.db"
    assert settings.ollama_url == "http://127.0.0.1:11434"
    assert settings.model == "llama3.2:1b"


def test_missing_env_file_is_ignored(tmp_path: Path) -> None:
    load_env_file(tmp_path / "absent.env")


def test_unknown_provider_names_the_variable(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_PROVIDER": "openai"})

    message = str(caught.value)
    assert "SKYLAR_PROVIDER" in message
    assert "ollama" in message


def test_negative_budget_is_rejected_readably(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"MONTHLY_CLOUD_BUDGET": "-5"})

    assert "MONTHLY_CLOUD_BUDGET" in str(caught.value)


def test_bad_url_is_rejected(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"OLLAMA_BASE_URL": "127.0.0.1:11434"})

    assert "OLLAMA_BASE_URL" in str(caught.value)


def test_secrets_are_hidden_in_repr_and_available_for_redaction(project: Path) -> None:
    settings = Settings.from_env(
        env={
            "SKYLAR_ACCESS_TOKEN": "secret-token-0123456789abcdef",
            "OPENAI_API_KEY": "sk-not-real-but-long",
        }
    )

    assert "secret-token" not in repr(settings)
    assert "sk-not-real-but-long" not in str(settings)
    assert set(settings.secret_values()) == {
        "secret-token-0123456789abcdef",
        "sk-not-real-but-long",
    }


def test_a_short_access_token_is_refused(project: Path) -> None:
    # "skylar" was the old default: one guessable word guarding every route.
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_ACCESS_TOKEN": "skylar"})

    message = str(caught.value)
    assert "SKYLAR_ACCESS_TOKEN" in message
    assert "24" in message


def test_a_long_access_token_is_accepted(project: Path) -> None:
    token = "a" * 24

    settings = Settings.from_env(env={"SKYLAR_ACCESS_TOKEN": token})

    assert settings.access_token.get_secret_value() == token


def test_an_empty_token_is_left_to_the_startup_check(project: Path) -> None:
    # A blank token means "not set yet"; the app refuses to start unless the
    # escape hatch is open, which is a separate rule with its own test.
    assert Settings.from_env(env={}).access_token.get_secret_value() == ""


def test_settings_are_frozen() -> None:
    settings = Settings(provider="fake")

    with pytest.raises(PydanticValidationError):
        settings.provider = "ollama"  # type: ignore[misc]


def test_an_unknown_llm_mode_names_the_variable(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"LLM_MODE": "bogus"})

    message = str(caught.value)
    assert "LLM_MODE" in message
    assert "local-only" in message or "cloud" in message


def test_the_bind_defaults_to_loopback(project: Path) -> None:
    settings = Settings.from_env(env={})

    assert settings.bind_host == "127.0.0.1"
    assert settings.allow_remote is False
    assert settings.remote_allowlist == ()


def test_a_non_loopback_bind_needs_the_switch(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_BIND_HOST": "100.64.0.5"})

    message = str(caught.value)
    assert "SKYLAR_BIND_HOST" in message
    assert "SKYLAR_ALLOW_REMOTE" in message


def test_a_non_loopback_bind_needs_an_allow_list(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_BIND_HOST": "100.64.0.5", "SKYLAR_ALLOW_REMOTE": "1"})

    assert "SKYLAR_REMOTE_ALLOWLIST" in str(caught.value)


def test_the_bind_address_must_be_on_the_allow_list(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(
            env={
                "SKYLAR_BIND_HOST": "100.64.0.5",
                "SKYLAR_ALLOW_REMOTE": "1",
                "SKYLAR_REMOTE_ALLOWLIST": "100.64.0.9",
            }
        )

    assert "SKYLAR_REMOTE_ALLOWLIST" in str(caught.value)


def test_an_allowed_overlay_address_is_accepted(project: Path) -> None:
    settings = Settings.from_env(
        env={
            "SKYLAR_BIND_HOST": "100.64.0.5",
            "SKYLAR_ALLOW_REMOTE": "1",
            "SKYLAR_REMOTE_ALLOWLIST": "100.64.0.0/10",
        }
    )

    assert settings.bind_host == "100.64.0.5"
    assert settings.allow_remote is True
    assert settings.remote_allowlist == ("100.64.0.0/10",)


@pytest.mark.parametrize("host", ["0.0.0.0", "::"])
def test_a_wildcard_bind_is_always_refused(project: Path, host: str) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(
            env={
                "SKYLAR_BIND_HOST": host,
                "SKYLAR_ALLOW_REMOTE": "1",
                "SKYLAR_REMOTE_ALLOWLIST": "0.0.0.0/0,::/0",
            }
        )

    assert "SKYLAR_BIND_HOST" in str(caught.value)


def test_a_bad_allow_list_entry_is_refused(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_REMOTE_ALLOWLIST": "not-an-address"})

    assert "SKYLAR_REMOTE_ALLOWLIST" in str(caught.value)
