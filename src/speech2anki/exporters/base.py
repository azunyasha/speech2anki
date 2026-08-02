"""Exporter protocol."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from speech2anki.cards.models import Card


@runtime_checkable
class Exporter(Protocol):
    """Replaceable card exporter."""

    name: str

    def export(self, cards: list[Card], output_path: Path) -> Path:
        """Write cards to disk and return the output path."""
        ...
