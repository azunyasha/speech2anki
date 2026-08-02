"""Exporter unit tests."""

from pathlib import Path

from speech2anki.cards.models import Card
from speech2anki.exporters import export_cards
from speech2anki.exporters.apkg import ApkgExporter
from speech2anki.exporters.csv import CsvExporter
from speech2anki.exporters.json_export import JsonExporter


def test_csv_export(sample_cards: list[Card], tmp_path: Path) -> None:
    path = CsvExporter().export(sample_cards, tmp_path / "out")
    assert path.suffix == ".csv"
    text = path.read_text(encoding="utf-8")
    assert "日本語" in text
    assert "word,reading,meaning" in text


def test_json_export(sample_cards: list[Card], tmp_path: Path) -> None:
    path = JsonExporter().export(sample_cards, tmp_path / "out")
    assert path.suffix == ".json"
    assert "Japanese" in path.read_text(encoding="utf-8")


def test_apkg_export(sample_cards: list[Card], tmp_path: Path) -> None:
    path = ApkgExporter().export(sample_cards, tmp_path / "out")
    assert path.suffix == ".apkg"
    assert path.stat().st_size > 0


def test_export_cards_multi(sample_cards: list[Card], tmp_path: Path) -> None:
    paths = export_cards(sample_cards, tmp_path, "deck", ["csv", "json"])
    assert len(paths) == 2
    assert {p.suffix for p in paths} == {".csv", ".json"}
