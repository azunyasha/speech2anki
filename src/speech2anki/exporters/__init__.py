"""Exporters package."""

from __future__ import annotations

from pathlib import Path

from speech2anki.cards.models import Card
from speech2anki.config.settings import ExportFormat
from speech2anki.exporters.apkg import ApkgExporter
from speech2anki.exporters.base import Exporter
from speech2anki.exporters.csv import CsvExporter
from speech2anki.exporters.json_export import JsonExporter


def get_exporter(fmt: ExportFormat | str) -> Exporter:
    """Return an exporter for the given format name."""
    mapping: dict[str, Exporter] = {
        "apkg": ApkgExporter(),
        "csv": CsvExporter(),
        "json": JsonExporter(),
    }
    if fmt not in mapping:
        raise ValueError(f"Unknown export format {fmt!r}")
    return mapping[fmt]


def export_cards(
    cards: list[Card],
    output_dir: Path,
    stem: str,
    formats: list[ExportFormat] | list[str],
) -> list[Path]:
    """Export cards in one or more formats."""
    paths: list[Path] = []
    for fmt in formats:
        exporter = get_exporter(fmt)
        path = exporter.export(cards, output_dir / stem)
        paths.append(path)
    return paths


__all__ = [
    "ApkgExporter",
    "CsvExporter",
    "Exporter",
    "JsonExporter",
    "export_cards",
    "get_exporter",
]
