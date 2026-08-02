"""Unit tests for card filters."""

from speech2anki.cards.filters import apply_filters
from speech2anki.cards.models import EnrichedLemma
from speech2anki.config.settings import FilterSettings


def test_dedupe_and_skip_particles(sample_enriched: list[EnrichedLemma]) -> None:
    settings = FilterSettings(dedupe=True, min_occurrences=1, min_confidence=0.0)
    result = apply_filters(sample_enriched, settings)
    lemmas = [r.token.lemma for r in result]
    assert "を" not in lemmas
    assert lemmas.count("日本語") == 1
    assert "話す" in lemmas


def test_jlpt_filter(sample_enriched: list[EnrichedLemma]) -> None:
    settings = FilterSettings(jlpt=["N2"], dedupe=True)
    result = apply_filters(sample_enriched, settings)
    assert result == []


def test_min_confidence(sample_enriched: list[EnrichedLemma]) -> None:
    settings = FilterSettings(min_confidence=0.8, dedupe=True)
    result = apply_filters(sample_enriched, settings)
    lemmas = [r.token.lemma for r in result]
    assert "話す" not in lemmas
    assert "日本語" in lemmas


def test_min_occurrences(sample_enriched: list[EnrichedLemma]) -> None:
    settings = FilterSettings(min_occurrences=2, dedupe=True)
    result = apply_filters(sample_enriched, settings)
    lemmas = [r.token.lemma for r in result]
    assert lemmas == ["日本語"]
