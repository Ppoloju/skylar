"""Phase 3.1: settings are typed, validated, and fail with a message you can act on."""

from pathlib import Path

import pytest
from pydantic import ValidationError as PydanticValidationError

from core.config import Settings, load_env_file, skylar_home
from core.errors import ConfigError


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point `.env` loading at an empty folder so the developer's file never leaks in."""
    monkeypatch.setattr("core.config.PROJECT_ROOT", tmp_path)
    return tmp_path


def test_defaults_are_local_and_free(project: Path) -> None:
    settings = Settings.from_env(env={})

    assert settings.provider == "fake"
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


def test_module_settings_use_one_environment_contract(project: Path) -> None:
    default = Settings.from_env(env={})
    assert default.use_module_m12 is False
    assert default.use_module_llm is False
    assert default.m12_base_url == "http://127.0.0.1:8823"
    assert default.llm_base_url == "http://127.0.0.1:8801"
    assert default.m12_token.get_secret_value() == ""
    assert default.llm_token.get_secret_value() == ""

    m12_token = "m12-bootstrap-token-0123456789abcdef"
    llm_token = "llm-bootstrap-token-0123456789abcdef"
    tuned = Settings.from_env(
        env={
            "USE_MODULE_M12": "1",
            "SKYLAR_MODULE_M12_URL": "http://127.0.0.1:8833/",
            "SKYLAR_MODULE_M12_TOKEN": m12_token,
            "USE_MODULE_LLM": "1",
            "SKYLAR_MODULE_LLM_URL": "http://127.0.0.1:8802/",
            "SKYLAR_MODULE_LLM_TOKEN": llm_token,
            "SKYLAR_MODULE_TOKEN_DIR": str(project / "tokens"),
            "SKYLAR_TLS_CERT": "",
            "SKYLAR_TLS_KEY": "",
            "SKYLAR_ALLOW_REMOTE": "0",
        }
    )
    assert tuned.use_module_m12 is True
    assert tuned.use_module_llm is True
    assert tuned.m12_base_url == "http://127.0.0.1:8833"
    assert tuned.llm_base_url == "http://127.0.0.1:8802"
    assert tuned.module_token_dir == project / "tokens"
    assert {m12_token, llm_token} <= set(tuned.secret_values())
    assert m12_token not in repr(tuned)
    assert llm_token not in repr(tuned)


def test_skylar_home_from_env_file_controls_defaults(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = project / "home"
    (project / ".env").write_text(f"SKYLAR_HOME={home}\n", encoding="utf-8")
    monkeypatch.delenv("SKYLAR_HOME", raising=False)

    assert skylar_home() == home
    settings = Settings.from_env(env={})
    assert settings.m12_data_dir == home / "modules" / "skylar-module-software-engineering" / "data"
    assert settings.llm_data_dir == home / "modules" / "skylar-module-llm" / "data"

    explicit = Settings.from_env(env={"SKYLAR_HOME": str(project / "other")})
    assert explicit.llm_data_dir == project / "other" / "modules" / "skylar-module-llm" / "data"


def test_a_bad_llm_module_url_names_the_variable(project: Path) -> None:
    with pytest.raises(ConfigError) as caught:
        Settings.from_env(env={"SKYLAR_MODULE_LLM_URL": "127.0.0.1:8801"})

    assert "SKYLAR_MODULE_LLM_URL" in str(caught.value)


def test_env_example_lists_module_settings() -> None:
    example = (Path(__file__).resolve().parents[1] / ".env.example").read_text(encoding="utf-8")
    names = ("USE_MODULE_M12", "SKYLAR_MODULE_M12_URL", "USE_MODULE_LLM")
    assert all(f"\n{name}=" in example for name in names)
    assert "\nSKYLAR_MODULE_LLM_TOKEN=\n" in example
    assert "\nSKYLAR_MODULE_LLM_URL=" in example
