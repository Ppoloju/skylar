"""SKYLAR voice: swappable speech-to-text and text-to-speech engines.

Phase 6.1 defines the two interfaces and the types they exchange. Engines are
added behind them, so the API never imports one by name.
"""

from voice.engines import VoiceEngines, build_voice
from voice.piper import PiperTextToSpeech
from voice.types import AudioClip, SpeechToText, TextToSpeech, Transcript
from voice.whisper import WhisperSpeechToText

__all__ = [
    "AudioClip",
    "PiperTextToSpeech",
    "SpeechToText",
    "TextToSpeech",
    "Transcript",
    "VoiceEngines",
    "WhisperSpeechToText",
    "build_voice",
]
__version__ = "0.0.0"
