"""Card builder tests."""

from speech2anki.cards.builder import build_cards, format_timestamp
from speech2anki.cards.models import EnrichedLemma, SourceInfo


def test_format_timestamp() -> None:
    assert format_timestamp(65) == "01:05"
    assert format_timestamp(3661) == "01:01:01"
    assert format_timestamp(None) == ""


def test_build_cards(
    sample_enriched: list[EnrichedLemma], sample_source: SourceInfo
) -> None:
    cards = build_cards(sample_enriched[:1], sample_source)
    assert len(cards) == 1
    assert cards[0].word == "日本語"
    assert cards[0].source_title == "demo"
    assert cards[0].meaning.startswith("Japanese")
