"""Tokenizer unit tests (requires sudachipy)."""

import pytest

from speech2anki.cards.models import Transcript, TranscriptSegment


@pytest.fixture
def tokenizer():
    pytest.importorskip("sudachipy")
    from speech2anki.tokenizer import create_tokenizer

    return create_tokenizer("sudachi")


def test_tokenize_text(tokenizer) -> None:
    tokens = tokenizer.tokenize_text("日本語を話す")
    lemmas = [t.lemma for t in tokens]
    assert "日本語" in lemmas or any("日本" in t.surface for t in tokens)
    assert any(t.pos for t in tokens)


def test_tokenize_transcript(tokenizer) -> None:
    transcript = Transcript(
        segments=(TranscriptSegment(text="水を飲む", start=0.0, end=1.5),)
    )
    tokens = tokenizer.tokenize_transcript(transcript)
    assert tokens
    assert tokens[0].sentence == "水を飲む"
    assert tokens[0].start is not None
