"""JSON exporter."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from speech2anki.cards.models import Card


class JsonExporter:
    """Export cards to JSON."""

    name = "json"

    def export(self, cards: list[Card], output_path: Path) -> Path:
        output_path = output_path.with_suffix(".json")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(card) for card in cards]
        output_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return output_path
