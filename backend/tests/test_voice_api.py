"""Phase 6.2 to 6.5: the voice routes, with fake engines so no model is needed."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient
from support import AUTH, prepare_database

from core.config import Settings
from skylar_api.main import create_app
from voice import AudioClip, Transcript, VoiceEngines

WAV = b"RIFF....WAVEfmt "


class FakeSpeechToText:
    name = "fake-stt"

    def __init__(self, text: str = "what is the weather") -> None:
        self.text = text
        self.heard: list[AudioClip] = []

    async def transcribe(self, audio: AudioClip) -> Transcript:
        self.heard.append(audio)
        return Transcript(text=self.text, language="en", duration_s=1.2)


class FakeTextToSpeech:
    name = "fake-tts"

    def __init__(self) -> None:
        self.spoken: list[tuple[str, float]] = []

    async def synthesize(self, text: str, *, speed: float = 1.0) -> AudioClip:
        self.spoken.append((text, speed))
        return AudioClip(data=b"RIFF-fake-speech", sample_rate=24_000)


def _app(settings: Settings, voice: VoiceEngines | None) -> TestClient:
    asyncio.run(prepare_database(settings.db_url))
    return TestClient(create_app(settings, voice=voice), headers=AUTH)


@pytest.fixture
def engines() -> VoiceEngines:
    return VoiceEngines(stt=FakeSpeechToText(), tts=FakeTextToSpeech())


def test_voice_status_names_the_engines(settings_factory: Any, engines: VoiceEngines) -> None:
    client = _app(settings_factory(), engines)

    body = client.get("/api/voice").json()

    assert body["available"] is True
    assert body["stt"] == "fake-stt"
    assert body["tts"] == "fake-tts"
    assert body["reason"] == ""


def test_voice_off_is_reported_instead_of_failing_the_app(settings_factory: Any) -> None:
    client = _app(settings_factory(voice_enabled=False), None)

    body = client.get("/api/voice").json()

    assert body["available"] is False
    assert "VOICE_ENABLED" in body["reason"]
    assert client.post("/api/voice/transcribe", content=WAV).status_code == 503


def test_transcribe_passes_the_recording_through(
    settings_factory: Any, engines: VoiceEngines
) -> None:
    client = _app(settings_factory(), engines)

    response = client.post(
        "/api/voice/transcribe", content=WAV, headers={"Content-Type": "audio/wav"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["text"] == "what is the weather"
    assert body["language"] == "en"
    assert body["duration_s"] == 1.2
    assert isinstance(body["ms"], float)
    stt = engines.stt
    assert isinstance(stt, FakeSpeechToText)
    assert stt.heard[0].data == WAV


def test_transcribe_refuses_an_empty_body(settings_factory: Any, engines: VoiceEngines) -> None:
    client = _app(settings_factory(), engines)

    response = client.post("/api/voice/transcribe", content=b"")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_request"


def test_transcribe_is_reachable_at_the_phase_6_path(
    settings_factory: Any, engines: VoiceEngines
) -> None:
    client = _app(settings_factory(), engines)

    assert client.post("/voice/transcribe", content=WAV).status_code == 200


def test_speak_returns_playable_audio(settings_factory: Any, engines: VoiceEngines) -> None:
    client = _app(settings_factory(speech_speed=1.25), engines)

    response = client.post("/api/voice/speak", json={"text": "hello there"})

    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.content == b"RIFF-fake-speech"
    assert response.headers["cache-control"] == "no-store"
    assert float(response.headers["x-speech-ms"]) >= 0
    tts = engines.tts
    assert isinstance(tts, FakeTextToSpeech)
    assert tts.spoken == [("hello there", 1.25)]


def test_speak_honours_a_requested_speed(settings_factory: Any, engines: VoiceEngines) -> None:
    client = _app(settings_factory(), engines)

    client.post("/api/voice/speak", json={"text": "faster", "speed": 1.75})

    tts = engines.tts
    assert isinstance(tts, FakeTextToSpeech)
    assert tts.spoken == [("faster", 1.75)]


def test_speak_rejects_an_impossible_speed(settings_factory: Any, engines: VoiceEngines) -> None:
    client = _app(settings_factory(), engines)

    assert client.post("/api/voice/speak", json={"text": "x", "speed": 9}).status_code == 400
    assert client.post("/api/voice/speak", json={"text": ""}).status_code == 400


def test_voice_routes_need_the_token(settings_factory: Any, engines: VoiceEngines) -> None:
    asyncio.run(prepare_database(settings_factory().db_url))
    client = TestClient(create_app(settings_factory(), voice=engines))

    assert client.get("/api/voice").status_code == 401
    assert client.post("/api/voice/transcribe", content=WAV).status_code == 401
    assert client.post("/api/voice/speak", json={"text": "hi"}).status_code == 401
