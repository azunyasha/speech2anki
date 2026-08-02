"""Build text-only Anki cards from enriched lemmas."""

from __future__ import annotations

from speech2anki.cards.models import Card, EnrichedLemma, SourceInfo


def format_timestamp(seconds: float | None) -> str:
    """Format seconds as HH:MM:SS."""
    if seconds is None:
        return ""
    total = max(int(seconds), 0)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def build_cards(
    items: list[EnrichedLemma],
    source: SourceInfo,
) -> list[Card]:
    """Convert enriched lemmas into exportable cards."""
    cards: list[Card] = []
    for item in items:
        tok = item.token
        cards.append(
            Card(
                word=tok.lemma or tok.surface,
                reading=tok.reading or "",
                meaning=item.meaning or "",
                jlpt=item.jlpt or "",
                frequency=(
                    str(item.frequency_rank) if item.frequency_rank is not None else ""
                ),
                pos=tok.pos,
                sentence=tok.sentence or "",
                timestamp=format_timestamp(tok.start),
                source_title=source.title,
                source_ref=source.ref,
            )
        )
    return cards
