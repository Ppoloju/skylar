"""SKYLAR voice: swappable speech-to-text and text-to-speech engines.

Phase 6.1 defines the two interfaces and the types they exchange. Engines are
added behind them, so the API never imports one by name.
"""

from voice.types import AudioClip, SpeechToText, TextToSpeech, Transcript

__all__ = ["AudioClip", "SpeechToText", "TextToSpeech", "Transcript"]
__version__ = "0.0.0"
