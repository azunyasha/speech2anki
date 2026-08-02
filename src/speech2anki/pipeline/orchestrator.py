"""End-to-end pipeline orchestrator."""

from __future__ import annotations

from speech2anki.asr.base import ASRBackend
from speech2anki.asr.faster_whisper import create_asr_backend
from speech2anki.audio.extractor import extract_wav
from speech2anki.cards.builder import build_cards
from speech2anki.cards.filters import apply_filters
from speech2anki.cards.models import PipelineResult, SourceInfo
from speech2anki.config.settings import PipelineSettings
from speech2anki.dictionary.jmdict import JMdictDictionary
from speech2anki.exporters import export_cards
from speech2anki.frequency.bccwj import FrequencyLookup
from speech2anki.jlpt.lookup import JlptLookup
from speech2anki.pipeline.enricher import Enricher
from speech2anki.pipeline.input_resolver import resolve_input
from speech2anki.pipeline.progress import ProgressCallback, ProgressTracker
from speech2anki.pipeline.segmenter import segment_sentences
from speech2anki.tokenizer import Tokenizer, create_tokenizer
from speech2anki.utils.logging import get_logger
from speech2anki.utils.paths import work_dir

logger = get_logger(__name__)


class PipelineOrchestrator:
    """
    Wire replaceable backends into the speech → Anki pipeline.

    Stages:
      input → download? → wav → ASR → segment → tokenize →
      enrich → filter → cards → export
    """

    def __init__(
        self,
        settings: PipelineSettings,
        *,
        asr: ASRBackend | None = None,
        tokenizer: Tokenizer | None = None,
        progress: ProgressCallback | None = None,
    ) -> None:
        self.settings = settings
        self.asr = asr or create_asr_backend(
            model=settings.asr.model,
            device=settings.asr.device,
            compute_type=settings.asr.compute_type,
            download_root=settings.asr.model_cache_dir,
        )
        self.tokenizer = tokenizer or create_tokenizer("auto")
        self.tracker = ProgressTracker(progress)

    def run(self, source: str) -> PipelineResult:
        result = PipelineResult()
        settings = self.settings
        work = work_dir()

        self.tracker.stage("input", "Resolving input", fraction=0.05)
        source_info = resolve_input(source, work=work)
        result.source = source_info
        result.stages_completed.append("input")

        self.tracker.stage("audio", "Extracting WAV", fraction=0.15)
        wav_path = extract_wav(source_info.path, output_dir=work)
        result.stages_completed.append("audio")

        self.tracker.stage("asr", "Running speech recognition", fraction=0.35)
        transcript = self.asr.transcribe(wav_path, language=settings.asr.language)
        result.stages_completed.append("asr")

        self.tracker.stage("segment", "Segmenting sentences", fraction=0.45)
        transcript = segment_sentences(transcript)
        result.stages_completed.append("segment")

        self.tracker.stage("tokenize", "Tokenizing Japanese", fraction=0.55)
        tokens = self.tokenizer.tokenize_transcript(transcript)
        result.stages_completed.append("tokenize")

        self.tracker.stage(
            "enrich", "Dictionary / JLPT / frequency lookup", fraction=0.7
        )
        enricher = Enricher(
            JMdictDictionary(settings.db_path),
            FrequencyLookup(settings.db_path),
            JlptLookup(settings.db_path),
        )
        enriched = enricher.enrich(tokens)
        result.stages_completed.append("enrich")

        self.tracker.stage("filter", "Applying filters", fraction=0.8)
        filtered = apply_filters(enriched, settings.filters)
        result.stages_completed.append("filter")

        self.tracker.stage("cards", "Building cards", fraction=0.88)
        cards = build_cards(filtered, source_info)
        result.cards = cards
        result.stages_completed.append("cards")
        self.tracker.emit(
            "cards",
            f"Built {len(cards)} cards",
            fraction=0.9,
            cards_so_far=len(cards),
        )

        self.tracker.stage("export", "Exporting", fraction=0.95)
        settings.output_dir.mkdir(parents=True, exist_ok=True)
        stem = _safe_stem(source_info)
        export_paths = export_cards(
            cards,
            settings.output_dir,
            stem,
            list(settings.export_formats),
        )
        result.export_paths = export_paths
        result.stages_completed.append("export")

        if (
            not settings.keep_work_files
            and wav_path.exists()
            and wav_path != source_info.path
        ):
            try:
                wav_path.unlink()
            except OSError:
                logger.debug("Could not remove work file %s", wav_path)

        self.tracker.stage(
            "done",
            f"Done — {len(cards)} cards",
            fraction=1.0,
        )
        return result


def _safe_stem(source: SourceInfo) -> str:
    raw = source.title or source.path.stem
    cleaned = "".join(c if c.isalnum() or c in "-_" else "_" for c in raw)
    return (cleaned[:60] or "speech2anki").strip("_")


def run_pipeline(
    source: str,
    settings: PipelineSettings,
    *,
    progress: ProgressCallback | None = None,
) -> PipelineResult:
    """Convenience entry point."""
    return PipelineOrchestrator(settings, progress=progress).run(source)
