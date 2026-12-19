"""Measure the local speech engines on this machine (Phase 6.7).

Synthesises a handful of short questions with Piper, transcribes each one with
faster-whisper, and prints the latency and the round-trip word accuracy. The
first call of each engine loads a model, so it is warmed up and excluded from
the numbers.

    uv run python scripts/voice_benchmark.py

Nothing is downloaded unless it is missing: Whisper fetches its model on the
first transcribe, and Piper's voice file has to be fetched once with
`uv run python -m piper.download_voices en_US-ljspeech-medium --data-dir voices`.
"""

from __future__ import annotations

import asyncio
import re
import time

from core.config import Settings
from voice import AudioClip, build_voice

PHRASES = [
    "What is on my calendar today?",
    "Summarise the notes from yesterday's meeting.",
    "Set a reminder for half past four.",
    "How much did I spend on cloud models this month?",
    "Explain the stop button in one sentence.",
]

WARM_UP = "Hello, this is SKYLAR."


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def _accuracy(spoken: str, heard: str) -> float:
    """Share of the original words the transcript matched, in order (crude WER)."""
    wanted, got = _words(spoken), set(_words(heard))
    if not wanted:
        return 1.0
    return sum(1 for word in wanted if word in got) / len(wanted)


async def main() -> None:
    settings = Settings.from_env()
    engines = build_voice(settings)
    print(f"piper voice : {settings.piper_voice}")
    print(f"whisper     : {settings.whisper_model} ({settings.whisper_compute_type})")

    warm = await engines.tts.synthesize(WARM_UP)
    await engines.stt.transcribe(warm)

    rows: list[tuple[str, float, float, float, float]] = []
    for phrase in PHRASES:
        started = time.perf_counter()
        clip = await engines.tts.synthesize(phrase)
        tts_ms = (time.perf_counter() - started) * 1000
        seconds = len(clip.data) / 2 / clip.sample_rate

        started = time.perf_counter()
        transcript = await engines.stt.transcribe(
            AudioClip(data=clip.data, sample_rate=clip.sample_rate)
        )
        stt_ms = (time.perf_counter() - started) * 1000

        rows.append((phrase, tts_ms, stt_ms, seconds, _accuracy(phrase, transcript.text)))
        print(f"\n{phrase}\n  heard: {transcript.text}")

    print("\n| phrase | audio s | tts ms | stt ms | word accuracy |")
    print("|---|---|---|---|---|")
    for phrase, tts_ms, stt_ms, seconds, score in rows:
        print(f"| {phrase} | {seconds:.2f} | {tts_ms:.0f} | {stt_ms:.0f} | {score * 100:.0f}% |")

    tts_all = sorted(row[1] for row in rows)
    stt_all = sorted(row[2] for row in rows)
    audio_all = sum(row[3] for row in rows)
    tts_total = sum(row[1] for row in rows) / 1000
    print(
        f"\nmedian tts {tts_all[len(tts_all) // 2]:.0f} ms, "
        f"median stt {stt_all[len(stt_all) // 2]:.0f} ms, "
        f"tts real-time factor {tts_total / audio_all:.3f}"
    )


if __name__ == "__main__":
    asyncio.run(main())
