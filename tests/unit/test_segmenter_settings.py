"""Segmenter and settings tests."""

from pathlib import Path

from speech2anki.cards.models import Transcript, TranscriptSegment
from speech2anki.config.settings import ensure_default_config, load_settings
from speech2anki.pipeline.segmenter import segment_sentences


def test_segment_sentences() -> None:
    transcript = Transcript(
        segments=(
            TranscriptSegment(
                text="今日はいい天気です。明日も晴れます！",
                start=0.0,
                end=4.0,
            ),
        )
    )
    result = segment_sentences(transcript)
    assert len(result.segments) == 2
    assert result.segments[0].text.endswith("。")


def test_load_settings_defaults(tmp_path: Path) -> None:
    cfg = tmp_path / "config.toml"
    ensure_default_config(cfg)
    settings = load_settings(cfg)
    assert settings.asr.model == "small"
    assert "apkg" in settings.export_formats
