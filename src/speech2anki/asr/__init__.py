"""ASR package."""

from speech2anki.asr.base import ASRBackend
from speech2anki.asr.faster_whisper import FasterWhisperBackend, create_asr_backend

__all__ = ["ASRBackend", "FasterWhisperBackend", "create_asr_backend"]
