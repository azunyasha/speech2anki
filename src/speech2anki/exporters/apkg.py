"""APKG exporter using genanki."""

from __future__ import annotations

import hashlib
from pathlib import Path

import genanki

from speech2anki.cards.models import Card

MODEL_ID = 1_982_736_451
DECK_ID_SEED = "speech2anki"


def _stable_id(text: str) -> int:
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


NOTE_MODEL = genanki.Model(
    MODEL_ID,
    "speech2anki Text",
    fields=[
        {"name": "Word"},
        {"name": "Reading"},
        {"name": "Meaning"},
        {"name": "JLPT"},
        {"name": "Frequency"},
        {"name": "POS"},
        {"name": "Sentence"},
        {"name": "Timestamp"},
        {"name": "SourceTitle"},
        {"name": "SourceRef"},
    ],
    templates=[
        {
            "name": "Recognition",
            "qfmt": "<div class='word'>{{Word}}</div>",
            "afmt": (
                "{{FrontSide}}<hr>"
                "<div class='reading'>{{Reading}}</div>"
                "<div class='meaning'>{{Meaning}}</div>"
                "<div class='meta'>JLPT {{JLPT}} · freq {{Frequency}} · {{POS}}</div>"
                "<div class='sentence'>{{Sentence}}</div>"
                "<div class='source'>{{SourceTitle}} ({{Timestamp}})</div>"
                "<div class='ref'>{{SourceRef}}</div>"
            ),
        }
    ],
    css="""
    .card { font-family: "Noto Sans JP", "Hiragino Sans", sans-serif; font-size: 22px; text-align: center; }
    .word { font-size: 36px; }
    .reading { color: #555; margin: 0.4em 0; }
    .meaning { margin: 0.5em 0; }
    .meta { font-size: 14px; color: #777; }
    .sentence { margin-top: 1em; font-size: 18px; }
    .source, .ref { font-size: 12px; color: #999; margin-top: 0.5em; }
    """,
)


class ApkgExporter:
    """Export cards to an Anki .apkg package."""

    name = "apkg"

    def export(self, cards: list[Card], output_path: Path) -> Path:
        output_path = output_path.with_suffix(".apkg")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        deck_name = "speech2anki"
        if cards:
            deck_name = f"speech2anki::{cards[0].source_title[:40]}"
        deck = genanki.Deck(_stable_id(DECK_ID_SEED + deck_name), deck_name)
        for card in cards:
            note = genanki.Note(
                model=NOTE_MODEL,
                fields=[
                    card.word,
                    card.reading,
                    card.meaning,
                    card.jlpt,
                    card.frequency,
                    card.pos,
                    card.sentence,
                    card.timestamp,
                    card.source_title,
                    card.source_ref,
                ],
            )
            deck.add_note(note)
        package = genanki.Package(deck)
        package.write_to_file(str(output_path))
        return output_path
