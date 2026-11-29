"""Phase 6.1: speech in and speech out are interfaces, not engines."""

from __future__ import annotations

import pytest

from voice import AudioClip, SpeechToText, TextToSpeech, Transcript


class FakeSpeechToText:
    name = "fake-stt"

    def __init__(self, text: str) -> None:
        self.text = text
        self.heard: list[AudioClip] = []

    async def transcribe(self, audio: AudioClip) -> Transcript:
        self.heard.append(audio)
        return Transcript(text=self.text, duration_s=1.5)


class FakeTextToSpeech:
    name = "fake-tts"

    def __init__(self) -> None:
        self.spoken: list[tuple[str, float]] = []

    async def synthesize(self, text: str, *, speed: float = 1.0) -> AudioClip:
        self.spoken.append((text, speed))
        return AudioClip(data=b"RIFF-fixture", sample_rate=24_000)


def test_a_clip_carries_its_own_playback_details() -> None:
    clip = AudioClip(data=b"RIFF-fixture")

    assert clip.format == "wav"
    assert clip.sample_rate == 16_000
    assert clip.channels == 1


def test_a_clip_cannot_be_empty_or_claim_impossible_playback_details() -> None:
    with pytest.raises(ValueError):
        AudioClip(data=b"")
    with pytest.raises(ValueError):
        AudioClip(data=b"RIFF", sample_rate=0)
    with pytest.raises(ValueError):
        AudioClip(data=b"RIFF", channels=0)


def test_a_transcript_knows_when_it_heard_nothing() -> None:
    assert Transcript(text="   ").is_empty
    assert not Transcript(text="what is on my calendar").is_empty


async def test_the_interfaces_exchange_plain_types() -> None:
    recorder = FakeSpeechToText("hello there")
    speaker = FakeTextToSpeech()

    assert isinstance(recorder, SpeechToText)
    assert isinstance(speaker, TextToSpeech)

    heard = await recorder.transcribe(AudioClip(data=b"RIFF-question"))
    assert heard.text == "hello there"
    assert heard.duration_s == 1.5
    assert recorder.heard[0].data == b"RIFF-question"

    spoken = await speaker.synthesize("hello back", speed=1.5)
    assert speaker.spoken == [("hello back", 1.5)]
    assert spoken.sample_rate == 24_000


def test_an_engine_that_only_has_a_name_is_not_an_engine() -> None:
    class Impostor:
        name = "impostor"

    assert not isinstance(Impostor(), SpeechToText)
    assert not isinstance(Impostor(), TextToSpeech)
