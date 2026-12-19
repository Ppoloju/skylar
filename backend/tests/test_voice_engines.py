"""Phase 6.2 and 6.3: the real engines, tested without downloading a model."""

from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from core.config import Settings
from core.errors import ConfigError, ProviderError
from voice import AudioClip, PiperTextToSpeech, WhisperSpeechToText, build_voice


def _voice_files(folder: Path, sample_rate: int = 22_050) -> Path:
    model = folder / "en_US-test.onnx"
    model.write_bytes(b"onnx")
    (folder / "en_US-test.onnx.json").write_text(
        f'{{"audio": {{"sample_rate": {sample_rate}}}}}', encoding="utf-8"
    )
    return model


def _engine(monkeypatch: pytest.MonkeyPatch, folder: Path) -> PiperTextToSpeech:
    monkeypatch.setattr("voice.piper.shutil.which", lambda _: "/usr/bin/piper")
    return PiperTextToSpeech(_voice_files(folder))


def _cli_only(engine: PiperTextToSpeech) -> PiperTextToSpeech:
    """Skip the resident worker, so the one-shot CLI path is what runs."""
    engine._worker_broken = True
    return engine


class FakeWorker:
    """A stand-in for the resident Piper process: a request in, a header and WAV out."""

    def __init__(self, payload: bytes, error: str | None = None) -> None:
        self.stdin = io.BytesIO()
        header = {"bytes": len(payload) if error is None else 0, "error": error}
        self.stdout = io.BytesIO(json.dumps(header).encode() + b"\n" + payload)

    def poll(self) -> None:
        return None

    def terminate(self) -> None:
        return None

    def wait(self, timeout: float | None = None) -> int:
        return 0


def test_a_missing_voice_file_says_how_to_download_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("voice.piper.shutil.which", lambda _: "/usr/bin/piper")

    with pytest.raises(ConfigError) as caught:
        PiperTextToSpeech(tmp_path / "en_US-ljspeech-medium.onnx")

    message = str(caught.value)
    assert "download_voices" in message
    assert "en_US-ljspeech-medium" in message


def test_a_missing_piper_program_is_a_config_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("voice.piper.shutil.which", lambda _: None)

    with pytest.raises(ConfigError) as caught:
        PiperTextToSpeech(_voice_files(tmp_path))

    assert "PIPER_BINARY" in str(caught.value)


def test_the_voice_file_says_its_own_sample_rate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("voice.piper.shutil.which", lambda _: "/usr/bin/piper")

    assert PiperTextToSpeech(_voice_files(tmp_path, 24_000)).sample_rate == 24_000


async def test_the_warm_worker_answers_without_starting_piper_again(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _engine(monkeypatch, tmp_path)
    worker = FakeWorker(b"RIFF-warm")
    engine._worker = worker  # type: ignore[assignment]

    clip = await engine.synthesize("hello there", speed=2.0)

    assert clip.data == b"RIFF-warm"
    assert json.loads(worker.stdin.getvalue().decode()) == {
        "text": "hello there",
        "length_scale": 0.5,
    }


async def test_a_broken_worker_falls_back_to_the_one_shot_cli(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _engine(monkeypatch, tmp_path)
    engine._worker = FakeWorker(b"", error="model exploded")  # type: ignore[assignment]

    def fake_run(command: list[str], **_: Any) -> SimpleNamespace:
        Path(command[command.index("--output_file") + 1]).write_bytes(b"RIFF-cli")
        return SimpleNamespace(returncode=0, stderr=b"")

    monkeypatch.setattr("voice.piper.subprocess.run", fake_run)

    clip = await engine.synthesize("hello")

    assert clip.data == b"RIFF-cli"
    assert engine._worker_broken is True


async def test_synthesize_turns_speed_into_piper_length_scale(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _cli_only(_engine(monkeypatch, tmp_path))
    commands: list[list[str]] = []

    def fake_run(command: list[str], **_: Any) -> SimpleNamespace:
        commands.append(command)
        # Piper's contract: the last flag is the output file it must write.
        Path(command[command.index("--output_file") + 1]).write_bytes(b"RIFF-speech")
        return SimpleNamespace(returncode=0, stderr=b"")

    monkeypatch.setattr("voice.piper.subprocess.run", fake_run)

    clip = await engine.synthesize("hello there", speed=2.0)

    assert clip.data == b"RIFF-speech"
    assert clip.sample_rate == 22_050
    assert commands[0][commands[0].index("--length-scale") + 1] == "0.500"


async def test_speed_is_kept_inside_what_piper_can_say(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _cli_only(_engine(monkeypatch, tmp_path))
    seen: list[str] = []

    def fake_run(command: list[str], **_: Any) -> SimpleNamespace:
        seen.append(command[command.index("--length-scale") + 1])
        Path(command[command.index("--output_file") + 1]).write_bytes(b"RIFF")
        return SimpleNamespace(returncode=0, stderr=b"")

    monkeypatch.setattr("voice.piper.subprocess.run", fake_run)

    await engine.synthesize("fast", speed=99)
    await engine.synthesize("slow", speed=0.01)

    assert seen == ["0.500", "2.000"]


async def test_synthesize_refuses_to_say_nothing(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _engine(monkeypatch, tmp_path)

    with pytest.raises(ValueError):
        await engine.synthesize("   ")


async def test_a_failing_piper_process_is_a_provider_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _cli_only(_engine(monkeypatch, tmp_path))
    monkeypatch.setattr(
        "voice.piper.subprocess.run",
        lambda *_, **__: SimpleNamespace(returncode=2, stderr=b"bad voice"),
    )

    with pytest.raises(ProviderError) as caught:
        await engine.synthesize("hello")

    assert "2" in str(caught.value)
    assert "bad voice" in str(caught.value)


async def test_a_timed_out_piper_is_a_provider_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    engine = _cli_only(_engine(monkeypatch, tmp_path))

    def fake_run(command: list[str], **_: Any) -> Any:
        raise subprocess.TimeoutExpired(command, 1)

    monkeypatch.setattr("voice.piper.subprocess.run", fake_run)

    with pytest.raises(ProviderError):
        await engine.synthesize("hello")


async def test_whisper_joins_its_segments_and_keeps_the_language() -> None:
    engine = WhisperSpeechToText("base")
    segments = [
        SimpleNamespace(text=" hello "),
        SimpleNamespace(text="there "),
        SimpleNamespace(text=""),
    ]
    info = SimpleNamespace(language="en", duration=2.5)
    engine.__dict__["_model"] = SimpleNamespace(transcribe=lambda *_, **__: (iter(segments), info))

    transcript = await engine.transcribe(AudioClip(data=b"RIFF"))

    assert transcript.text == "hello there"
    assert transcript.language == "en"
    assert transcript.duration_s == 2.5


async def test_a_whisper_failure_is_a_provider_error() -> None:
    engine = WhisperSpeechToText("base")

    def explode(*_: Any, **__: Any) -> None:
        raise RuntimeError("no decoder")

    engine.__dict__["_model"] = SimpleNamespace(transcribe=explode)

    with pytest.raises(ProviderError) as caught:
        await engine.transcribe(AudioClip(data=b"not audio"))

    assert caught.value.provider == "faster-whisper"
    assert "no decoder" in str(caught.value)


def test_whisper_can_still_decode_the_audio_library_pyav_provides() -> None:
    """faster-whisper 1.2.1 passes `metadata_errors`, which PyAV 19 removed."""
    import wave

    from faster_whisper.audio import decode_audio

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16_000)
        wav.writeframes(b"\x00\x00" * 1_600)

    samples = decode_audio(io.BytesIO(buffer.getvalue()))

    assert samples.size == 1_600


def test_build_voice_uses_the_configured_names(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("voice.piper.shutil.which", lambda _: "/usr/bin/piper")
    _voice_files(tmp_path)
    settings = Settings(voice_dir=tmp_path, piper_voice="en_US-test", speech_speed=1.5)

    engines = build_voice(settings)

    assert isinstance(engines.stt, WhisperSpeechToText)
    assert engines.stt.model_size == "tiny.en"
    assert engines.stt.cpu_threads == 2
    assert isinstance(engines.tts, PiperTextToSpeech)
    assert engines.tts.speed == 1.5


def test_build_voice_reports_a_missing_voice(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("voice.piper.shutil.which", lambda _: "/usr/bin/piper")

    with pytest.raises(ConfigError):
        build_voice(Settings(voice_dir=tmp_path))
