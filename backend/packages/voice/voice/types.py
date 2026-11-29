"""Speech in and speech out, in one shape, whatever engine produces them.

The API and the UI only ever see `Transcript` and `AudioClip`, so an engine can
be swapped without touching a route. Both protocols are async because the
implementations block on a model and run in a worker thread.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

__all__ = ["AudioClip", "SpeechToText", "TextToSpeech", "Transcript"]


@dataclass(frozen=True, slots=True)
class AudioClip:
    """Mono PCM in a container the browser can play."""

    data: bytes
    format: str = "wav"
    sample_rate: int = 16_000
    channels: int = 1

    def __post_init__(self) -> None:
        if not self.data:
            raise ValueError("an audio clip needs some audio")
        if self.sample_rate <= 0:
            raise ValueError("sample rate must be positive")
        if self.channels <= 0:
            raise ValueError("channel count must be positive")


@dataclass(frozen=True, slots=True)
class Transcript:
    """What a speech-to-text engine heard, with the timings latency work needs."""

    text: str
    language: str = "en"
    duration_s: float = 0.0

    @property
    def is_empty(self) -> bool:
        """True when the clip held silence or noise rather than words."""
        return not self.text.strip()


@runtime_checkable
class SpeechToText(Protocol):
    """Turns a recorded clip into words. Engine name is for logs and the UI."""

    name: str

    async def transcribe(self, audio: AudioClip) -> Transcript: ...


@runtime_checkable
class TextToSpeech(Protocol):
    """Turns words into a clip the browser can play.

    `speed` is a multiplier: 1.0 is the engine's natural pace, 2.0 is twice as
    fast. Engines that cannot honour it exactly should stay as close as they can.
    """

    name: str

    async def synthesize(self, text: str, *, speed: float = 1.0) -> AudioClip: ...
