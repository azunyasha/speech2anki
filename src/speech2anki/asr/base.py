"""ASR backend protocol and shared types."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from speech2anki.cards.models import Transcript


@runtime_checkable
class ASRBackend(Protocol):
    """Replaceable speech-recognition backend."""

    name: str

    def transcribe(self, wav_path: Path, *, language: str = "ja") -> Transcript:
        """Transcribe a WAV file into a timed transcript."""
        ...
