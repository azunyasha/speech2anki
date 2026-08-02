"""CSV exporter."""

from __future__ import annotations

import csv
from pathlib import Path

from speech2anki.cards.models import Card

FIELDNAMES = [
    "word",
    "reading",
    "meaning",
    "jlpt",
    "frequency",
    "pos",
    "sentence",
    "timestamp",
    "source_title",
    "source_ref",
]


class CsvExporter:
    """Export cards to CSV."""

    name = "csv"

    def export(self, cards: list[Card], output_path: Path) -> Path:
        output_path = output_path.with_suffix(".csv")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
            writer.writeheader()
            for card in cards:
                writer.writerow(
                    {
                        "word": card.word,
                        "reading": card.reading,
                        "meaning": card.meaning,
                        "jlpt": card.jlpt,
                        "frequency": card.frequency,
                        "pos": card.pos,
                        "sentence": card.sentence,
                        "timestamp": card.timestamp,
                        "source_title": card.source_title,
                        "source_ref": card.source_ref,
                    }
                )
        return output_path
