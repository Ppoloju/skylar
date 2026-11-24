"""Speech to text with faster-whisper, loaded on first use.

The first call also downloads the model (about 140 MB for `base`) and loads it
into memory, which takes seconds; later calls reuse it. Loading is deferred so
the API starts without touching a model it may never need.
"""

from __future__ import annotations

import asyncio
import io
from functools import cached_property
from typing import TYPE_CHECKING, Any

from core.errors import ProviderError
from voice.types import AudioClip, Transcript

if TYPE_CHECKING:
    from faster_whisper import WhisperModel

__all__ = ["WhisperSpeechToText"]


class WhisperSpeechToText:
    """One interface, one model, one cached instance per process."""

    name = "faster-whisper"

    def __init__(
        self,
        model_size: str = "tiny.en",
        *,
        device: str = "cpu",
        compute_type: str = "int8",
        cpu_threads: int = 2,
        language: str | None = None,
    ) -> None:
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.cpu_threads = cpu_threads
        self.language = language or None

    @cached_property
    def _model(self) -> WhisperModel:
        # Imported here so a checkout that never uses voice does not pay for it.
        from faster_whisper import WhisperModel

        return WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type,
            cpu_threads=self.cpu_threads,
        )

    async def transcribe(self, audio: AudioClip) -> Transcript:
        """Decode the clip off the event loop; the model blocks while it works."""
        try:
            text, language, duration = await asyncio.to_thread(self._transcribe, audio)
        except ProviderError:
            raise
        except Exception as error:  # a decode failure must not look like a server bug
            raise ProviderError(
                f"whisper could not transcribe the clip: {type(error).__name__}: {error}",
                provider=self.name,
            ) from error
        return Transcript(text=text, language=language, duration_s=duration)

    def _transcribe(self, audio: AudioClip) -> tuple[str, str, float]:
        # A file-like object works for WAV and for the browser's WebM/Opus, which
        # PyAV decodes, so the API can pass the upload through untouched.
        segments, info = self._model.transcribe(
            io.BytesIO(audio.data),
            language=self.language,
            beam_size=1,
            vad_filter=True,
            # Timestamps are never shown, and computing them costs a pass.
            without_timestamps=True,
        )
        parts: list[str] = []
        for segment in segments:
            piece = str(getattr(segment, "text", "")).strip()
            if piece:
                parts.append(piece)
        details: Any = info
        return (
            " ".join(parts).strip(),
            str(getattr(details, "language", "") or ""),
            float(getattr(details, "duration", 0.0) or 0.0),
        )
