"""Vocabulary filters for card generation."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from speech2anki.cards.models import EnrichedLemma
from speech2anki.config.settings import FilterSettings
from speech2anki.jlpt.lookup import JLPT_ORDER

PROPER_NOUN_POS = {"名詞"}  # checked with finer POS when available
PROPER_NOUN_MARKERS = ("固有名詞",)


def load_known_words(path: Path | None) -> set[str]:
    """Load a newline-separated known-words list."""
    if path is None or not path.is_file():
        return set()
    words: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        item = line.strip()
        if item and not item.startswith("#"):
            words.add(item)
    return words


def apply_filters(
    items: list[EnrichedLemma],
    settings: FilterSettings,
) -> list[EnrichedLemma]:
    """Apply all configured filters and return surviving lemmas."""
    known = load_known_words(settings.known_words_file)

    # Count occurrences by lemma before filtering.
    counts = Counter(item.token.lemma for item in items)
    enriched_with_counts = [
        EnrichedLemma(
            token=item.token,
            meaning=item.meaning,
            jlpt=item.jlpt,
            frequency_rank=item.frequency_rank,
            occurrences=counts[item.token.lemma],
        )
        for item in items
    ]

    filtered: list[EnrichedLemma] = []
    seen: set[str] = set()

    for item in enriched_with_counts:
        tok = item.token
        lemma = tok.lemma

        if (
            settings.min_confidence > 0
            and tok.confidence is not None
            and tok.confidence < settings.min_confidence
        ):
            continue

        if lemma in known:
            continue

        if item.occurrences < settings.min_occurrences:
            continue

        if settings.ignore_proper_nouns and _is_proper_noun(tok.pos, lemma):
            continue

        if settings.jlpt:
            allowed = {lv.upper() for lv in settings.jlpt}
            if item.jlpt is None or item.jlpt.upper() not in allowed:
                continue

        if settings.max_frequency_rank is not None:
            if item.frequency_rank is None:
                continue
            if item.frequency_rank > settings.max_frequency_rank:
                continue

        if settings.include_pos and not any(
            tok.pos.startswith(p) for p in settings.include_pos
        ):
            continue

        if settings.exclude_pos and any(
            tok.pos.startswith(p) for p in settings.exclude_pos
        ):
            continue

        # Skip particles, punctuation, symbols by default when no include list.
        if not settings.include_pos and tok.pos in {
            "助詞",
            "助動詞",
            "補助記号",
            "記号",
            "空白",
            "UNK",
        }:
            continue

        # Skip kana-only single particles-like short items without kanji/meaning.
        if len(lemma) == 1 and item.meaning is None:
            continue

        if settings.dedupe:
            if lemma in seen:
                continue
            seen.add(lemma)

        filtered.append(item)

    return filtered


def _is_proper_noun(pos: str, lemma: str) -> bool:
    del lemma  # reserved for future heuristics
    return any(marker in pos for marker in PROPER_NOUN_MARKERS)


def jlpt_rank(level: str | None) -> int:
    """Numeric sort key for JLPT levels."""
    if level is None:
        return 0
    return JLPT_ORDER.get(level.upper(), 0)
