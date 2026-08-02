"""Integration smoke tests without real ASR/FFmpeg when mocked."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from speech2anki.cards.models import (
    Transcript,
    TranscriptSegment,
    WordTimestamp,
)
from speech2anki.config.settings import FilterSettings, PipelineSettings
from speech2anki.pipeline.orchestrator import PipelineOrchestrator


@pytest.mark.integration
def test_pipeline_with_mocks(tmp_path: Path, tmp_db: Path) -> None:
    media = tmp_path / "clip.mp3"
    media.write_bytes(b"fake")
    wav = tmp_path / "clip.wav"
    wav.write_bytes(b"RIFF")

    transcript = Transcript(
        segments=(
            TranscriptSegment(
                text="日本語を話す。",
                start=0.0,
                end=2.0,
                words=(
                    WordTimestamp("日本語", 0.0, 1.0, 0.9),
                    WordTimestamp("を", 1.0, 1.2, 0.9),
                    WordTimestamp("話す", 1.2, 2.0, 0.9),
                ),
            ),
        )
    )

    asr = MagicMock()
    asr.transcribe.return_value = transcript
    asr.name = "mock"

    pytest.importorskip("sudachipy")
    from speech2anki.tokenizer import create_tokenizer

    settings = PipelineSettings(
        db_path=tmp_db,
        output_dir=tmp_path / "out",
        export_formats=["json", "csv"],
        filters=FilterSettings(dedupe=True, ignore_proper_nouns=True),
        keep_work_files=True,
    )

    # Patch extract_wav and resolve via monkeypatch on modules used by orchestrator.
    import speech2anki.pipeline.orchestrator as orch

    original_extract = orch.extract_wav
    original_resolve = orch.resolve_input

    from speech2anki.cards.models import SourceInfo

    def fake_resolve(source: str, *, work: Path | None = None) -> SourceInfo:
        return SourceInfo(title="clip", ref=str(media), path=media)

    def fake_extract(source: Path, *, output_dir: Path | None = None) -> Path:
        return wav

    orch.extract_wav = fake_extract  # type: ignore[assignment]
    orch.resolve_input = fake_resolve  # type: ignore[assignment]
    try:
        result = PipelineOrchestrator(
            settings,
            asr=asr,
            tokenizer=create_tokenizer("sudachi"),
        ).run(str(media))
    finally:
        orch.extract_wav = original_extract  # type: ignore[assignment]
        orch.resolve_input = original_resolve  # type: ignore[assignment]

    assert result.cards
    assert any(c.word == "日本語" for c in result.cards)
    assert len(result.export_paths) == 2
    assert all(p.exists() for p in result.export_paths)
