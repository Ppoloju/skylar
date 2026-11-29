"""Which engines answer, built from settings. Models load on their first use."""

from __future__ import annotations

from dataclasses import dataclass

from core.config import Settings
from voice.piper import PiperTextToSpeech
from voice.types import SpeechToText, TextToSpeech
from voice.whisper import WhisperSpeechToText

__all__ = ["VoiceEngines", "build_voice"]


@dataclass(frozen=True, slots=True)
class VoiceEngines:
    """The two halves of voice, so tests can pass fakes and the API one object."""

    stt: SpeechToText
    tts: TextToSpeech


def build_voice(settings: Settings) -> VoiceEngines:
    """The configured local engines. Raises `ConfigError` when one cannot run."""
    return VoiceEngines(
        stt=WhisperSpeechToText(
            settings.whisper_model,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
            cpu_threads=settings.whisper_cpu_threads,
            language=settings.whisper_language or None,
        ),
        tts=PiperTextToSpeech(
            settings.voice_dir / f"{settings.piper_voice}.onnx",
            binary=settings.piper_binary,
            speed=settings.speech_speed,
        ),
    )
