"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

from speech2anki.cards.models import (
    Card,
    EnrichedLemma,
    SourceInfo,
    Token,
    Transcript,
    TranscriptSegment,
    WordTimestamp,
)
from speech2anki.dictionary.schema import init_schema


@pytest.fixture
def tmp_db(tmp_path: Path) -> Path:
    """Create a small lexicon DB for tests."""
    db_path = tmp_path / "lexicon.sqlite3"
    conn = init_schema(db_path)
    samples = [
        ("日本語", "ニホンゴ", "名詞", "Japanese (language)", "N5", 120),
        ("話す", "ハナス", "動詞", "to talk; to speak", "N5", 200),
        ("東京", "トウキョウ", "名詞", "Tokyo", "N5", 50),
    ]
    for lemma, reading, pos, gloss, jlpt, rank in samples:
        conn.execute(
            "INSERT INTO jmdict_entries (lemma, reading, pos, gloss_en) VALUES (?,?,?,?)",
            (lemma, reading, pos, gloss),
        )
        conn.execute(
            "INSERT OR REPLACE INTO jlpt_vocab (lemma, reading, level) VALUES (?,?,?)",
            (lemma, reading, jlpt),
        )
        conn.execute(
            "INSERT OR REPLACE INTO frequency (lemma, rank, count) VALUES (?,?,?)",
            (lemma, rank, 1000),
        )
    conn.commit()
    conn.close()
    return db_path


@pytest.fixture
def sample_transcript() -> Transcript:
    return Transcript(
        segments=(
            TranscriptSegment(
                text="日本語を話す。",
                start=0.0,
                end=2.0,
                words=(
                    WordTimestamp("日本語", 0.0, 1.0, 0.9),
                    WordTimestamp("を", 1.0, 1.2, 0.95),
                    WordTimestamp("話す", 1.2, 2.0, 0.88),
                ),
                confidence=0.9,
            ),
        ),
        language="ja",
    )


@pytest.fixture
def sample_cards() -> list[Card]:
    return [
        Card(
            word="日本語",
            reading="ニホンゴ",
            meaning="Japanese (language)",
            jlpt="N5",
            frequency="120",
            pos="名詞",
            sentence="日本語を話す。",
            timestamp="00:00",
            source_title="demo",
            source_ref="demo.wav",
        ),
        Card(
            word="話す",
            reading="ハナス",
            meaning="to talk; to speak",
            jlpt="N5",
            frequency="200",
            pos="動詞",
            sentence="日本語を話す。",
            timestamp="00:01",
            source_title="demo",
            source_ref="demo.wav",
        ),
    ]


@pytest.fixture
def sample_source(tmp_path: Path) -> SourceInfo:
    path = tmp_path / "demo.wav"
    path.write_bytes(b"RIFF")
    return SourceInfo(title="demo", ref=str(path), path=path, is_video=False)


@pytest.fixture
def sample_enriched() -> list[EnrichedLemma]:
    return [
        EnrichedLemma(
            token=Token(
                surface="日本語",
                lemma="日本語",
                reading="ニホンゴ",
                pos="名詞",
                start=0.0,
                end=1.0,
                confidence=0.9,
                sentence="日本語を話す。",
            ),
            meaning="Japanese (language)",
            jlpt="N5",
            frequency_rank=120,
            occurrences=2,
        ),
        EnrichedLemma(
            token=Token(
                surface="日本語",
                lemma="日本語",
                reading="ニホンゴ",
                pos="名詞",
                start=3.0,
                end=4.0,
                confidence=0.9,
                sentence="日本語が好き。",
            ),
            meaning="Japanese (language)",
            jlpt="N5",
            frequency_rank=120,
            occurrences=2,
        ),
        EnrichedLemma(
            token=Token(
                surface="を",
                lemma="を",
                reading="ヲ",
                pos="助詞",
                start=1.0,
                end=1.2,
                confidence=0.95,
                sentence="日本語を話す。",
            ),
            meaning=None,
            jlpt=None,
            frequency_rank=None,
            occurrences=1,
        ),
        EnrichedLemma(
            token=Token(
                surface="話す",
                lemma="話す",
                reading="ハナス",
                pos="動詞",
                start=1.2,
                end=2.0,
                confidence=0.5,
                sentence="日本語を話す。",
            ),
            meaning="to talk; to speak",
            jlpt="N5",
            frequency_rank=200,
            occurrences=1,
        ),
    ]
