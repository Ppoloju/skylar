"""Text to speech with Piper, run as a separate program.

ADR-013: `piper-tts` is GPL-3.0-or-later because it embeds espeak-ng. Calling the
installed program over a pipe keeps it a separate work from SKYLAR's MIT code.

Loading the model costs about two seconds, which would eat most of the latency
budget, so a small resident worker (`voice.piper_worker`) is started on the first
request and reused. If that worker cannot start or dies, the one-shot CLI takes
over: slower, but the assistant still speaks.
"""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import IO, Any

from core.errors import ConfigError, ProviderError
from voice.types import AudioClip

__all__ = ["PiperTextToSpeech"]

# Piper's own bounds are looser; beyond this the result is unintelligible.
MIN_SPEED = 0.5
MAX_SPEED = 2.0
DEFAULT_SAMPLE_RATE = 22_050


class PiperTextToSpeech:
    """One pinned voice, with a per-request speed multiplier."""

    name = "piper"

    def __init__(
        self,
        model_path: Path | str,
        *,
        binary: str = "piper",
        speed: float = 1.0,
        timeout_s: float = 60.0,
    ) -> None:
        self.model_path = Path(model_path)
        self.binary = binary
        self.speed = speed
        self.timeout_s = timeout_s
        if shutil.which(binary) is None:
            raise ConfigError(
                f"piper is not on PATH as {binary!r}: install it with "
                "`uv sync`, or set PIPER_BINARY to its path"
            )
        if not self.model_path.is_file():
            raise ConfigError(
                f"piper voice model not found: {self.model_path}. Download it with "
                f"`uv run python -m piper.download_voices {self.model_path.stem} "
                f"--data-dir {self.model_path.parent}`"
            )
        self._worker: subprocess.Popen[bytes] | None = None
        self._worker_broken = False
        # Requests are answered one at a time: one pipe, one voice, one at a time.
        self._worker_lock = threading.Lock()

    @property
    def sample_rate(self) -> int:
        """Read from the voice's own config, so a different voice still plays."""
        config = self.model_path.with_suffix(self.model_path.suffix + ".json")
        try:
            audio = json.loads(config.read_text(encoding="utf-8")).get("audio", {})
            return int(audio.get("sample_rate", DEFAULT_SAMPLE_RATE))
        except (OSError, ValueError, TypeError, AttributeError):
            return DEFAULT_SAMPLE_RATE

    async def synthesize(self, text: str, *, speed: float | None = None) -> AudioClip:
        spoken = text.strip()
        if not spoken:
            raise ValueError("nothing to say")
        chosen = self.speed if speed is None else speed
        chosen = min(MAX_SPEED, max(MIN_SPEED, chosen))
        # Piper calls it a length scale: larger is slower, so it is the inverse.
        length_scale = 1.0 / chosen
        try:
            data = await asyncio.to_thread(self._speak, spoken, length_scale)
        except ProviderError:
            raise
        except (OSError, subprocess.SubprocessError) as error:
            raise ProviderError(
                f"piper could not run: {type(error).__name__}: {error}",
                provider=self.name,
            ) from error
        return AudioClip(data=data, sample_rate=self.sample_rate)

    def close(self) -> None:
        """Stop the resident worker; the next request starts a new one."""
        worker = self._worker
        self._worker = None
        if worker is not None and worker.poll() is None:
            worker.terminate()
            try:
                worker.wait(timeout=5)
            except subprocess.TimeoutExpired:
                worker.kill()

    def _speak(self, text: str, length_scale: float) -> bytes:
        """The warm worker first; the one-shot CLI if it is unavailable."""
        if not self._worker_broken:
            try:
                return self._ask_worker(text, length_scale)
            except ProviderError:
                # A dead worker is a slow reply, not a failed one.
                self._worker_broken = True
                self.close()
        return self._run_cli(text, length_scale)

    def _ask_worker(self, text: str, length_scale: float) -> bytes:
        with self._worker_lock:
            worker = self._start_worker()
            assert worker.stdin is not None and worker.stdout is not None
            request = json.dumps({"text": text, "length_scale": length_scale}) + "\n"
            worker.stdin.write(request.encode("utf-8"))
            worker.stdin.flush()
            header_line = worker.stdout.readline()
            if not header_line:
                raise ProviderError("the piper worker stopped", provider=self.name)
            try:
                header: dict[str, Any] = json.loads(header_line)
            except ValueError as error:
                raise ProviderError(
                    f"the piper worker sent no header: {error}", provider=self.name
                ) from error
            if header.get("error"):
                raise ProviderError(f"piper failed: {header['error']}", provider=self.name)
            return _read_exactly(worker.stdout, int(header["bytes"]))

    def _start_worker(self) -> subprocess.Popen[bytes]:
        if self._worker is not None and self._worker.poll() is None:
            return self._worker
        try:
            self._worker = subprocess.Popen(
                [sys.executable, "-m", "voice.piper_worker", str(self.model_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                bufsize=0,
            )
        except OSError as error:
            raise ProviderError(
                f"the piper worker could not start: {error}", provider=self.name
            ) from error
        return self._worker

    def _run_cli(self, text: str, length_scale: float) -> bytes:
        """One process per reply: text on stdin, WAV on disk, bytes back."""
        with tempfile.TemporaryDirectory(prefix="skylar-voice-") as folder:
            output = Path(folder) / "speech.wav"
            completed = subprocess.run(
                [
                    self.binary,
                    "--model",
                    str(self.model_path),
                    "--output_file",
                    str(output),
                    "--length-scale",
                    f"{length_scale:.3f}",
                ],
                input=text.encode("utf-8"),
                capture_output=True,
                timeout=self.timeout_s,
                check=False,
            )
            if completed.returncode != 0:
                detail = completed.stderr.decode("utf-8", errors="replace").strip()[-500:]
                raise ProviderError(
                    f"piper exited with {completed.returncode}: {detail or 'no message'}",
                    provider=self.name,
                )
            if not output.is_file():
                raise ProviderError("piper produced no audio file", provider=self.name)
            return output.read_bytes()


def _read_exactly(stream: IO[bytes], size: int) -> bytes:
    """A pipe may hand back short reads; the protocol promises `size` bytes."""
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        chunk = stream.read(remaining)
        if not chunk:
            raise ProviderError("the piper worker closed mid-audio", provider="piper")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)
