"""Domain models for ASR transcripts, tokens, and Anki cards."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True, slots=True)
class WordTimestamp:
    """A single recognized word with timing and confidence."""

    text: str
    start: float
    end: float
    confidence: float = 1.0


@dataclass(frozen=True, slots=True)
class TranscriptSegment:
    """A contiguous ASR segment (often sentence-like)."""

    text: str
    start: float
    end: float
    words: tuple[WordTimestamp, ...] = ()
    confidence: float = 1.0


@dataclass(frozen=True, slots=True)
class Transcript:
    """Full transcription of a media file."""

    segments: tuple[TranscriptSegment, ...]
    language: str = "ja"
    source_path: Path | None = None

    @property
    def text(self) -> str:
        return "".join(seg.text for seg in self.segments)


@dataclass(frozen=True, slots=True)
class Token:
    """A tokenized Japanese unit."""

    surface: str
    lemma: str
    reading: str
    pos: str
    start: float | None = None
    end: float | None = None
    confidence: float | None = None
    sentence: str | None = None


@dataclass(frozen=True, slots=True)
class EnrichedLemma:
    """A lemma enriched with dictionary / frequency / JLPT data."""

    token: Token
    meaning: str | None = None
    jlpt: str | None = None
    frequency_rank: int | None = None
    occurrences: int = 1


@dataclass(frozen=True, slots=True)
class Card:
    """Text-only Anki card payload."""

    word: str
    reading: str
    meaning: str
    jlpt: str
    frequency: str
    pos: str
    sentence: str
    timestamp: str
    source_title: str
    source_ref: str


@dataclass(slots=True)
class SourceInfo:
    """Metadata about the input media."""

    title: str
    ref: str  # URL or filename
    path: Path
    is_video: bool = False


@dataclass(slots=True)
class PipelineResult:
    """Result of a full pipeline run."""

    cards: list[Card] = field(default_factory=list)
    source: SourceInfo | None = None
    export_paths: list[Path] = field(default_factory=list)
    stages_completed: list[str] = field(default_factory=list)
