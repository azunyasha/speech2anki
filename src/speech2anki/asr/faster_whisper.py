"""Faster-Whisper (CTranslate2) ASR backend."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from speech2anki.cards.models import Transcript, TranscriptSegment, WordTimestamp
from speech2anki.config.settings import DeviceChoice, WhisperModel
from speech2anki.utils.logging import get_logger
from speech2anki.utils.paths import models_dir

logger = get_logger(__name__)


def resolve_device(device: DeviceChoice) -> str:
    """Map user device choice to a Faster-Whisper device string."""
    if device == "auto":
        try:
            import ctranslate2

            if ctranslate2.get_cuda_device_count() > 0:
                return "cuda"
        except Exception:
            pass
        return "cpu"
    return device


def resolve_compute_type(device: str, compute_type: str) -> str:
    """Pick a sensible compute type when left at default."""
    if compute_type != "default":
        return compute_type
    return "float16" if device == "cuda" else "int8"


class FasterWhisperBackend:
    """Offline ASR via Faster-Whisper."""

    name = "faster-whisper"

    def __init__(
        self,
        model: WhisperModel | str = "small",
        device: DeviceChoice = "auto",
        compute_type: str = "default",
        download_root: Path | None = None,
    ) -> None:
        self.model_size = model
        self.device_choice = device
        self.compute_type_setting = compute_type
        self.download_root = download_root or models_dir()
        self._model: Any = None

    def _load(self) -> Any:
        if self._model is not None:
            return self._model
        from faster_whisper import WhisperModel

        device = resolve_device(self.device_choice)
        compute_type = resolve_compute_type(device, self.compute_type_setting)
        logger.info(
            "Loading Faster-Whisper model=%s device=%s compute_type=%s",
            self.model_size,
            device,
            compute_type,
        )
        self._model = WhisperModel(
            self.model_size,
            device=device,
            compute_type=compute_type,
            download_root=str(self.download_root),
        )
        return self._model

    def transcribe(self, wav_path: Path, *, language: str = "ja") -> Transcript:
        model = self._load()
        segments_iter, _info = model.transcribe(
            str(wav_path),
            language=language,
            word_timestamps=True,
            vad_filter=True,
        )
        segments: list[TranscriptSegment] = []
        for seg in segments_iter:
            words: list[WordTimestamp] = []
            if seg.words:
                for w in seg.words:
                    words.append(
                        WordTimestamp(
                            text=w.word,
                            start=float(w.start or seg.start),
                            end=float(w.end or seg.end),
                            confidence=float(w.probability or 1.0),
                        )
                    )
            avg_conf = sum(w.confidence for w in words) / len(words) if words else 1.0
            segments.append(
                TranscriptSegment(
                    text=seg.text.strip(),
                    start=float(seg.start),
                    end=float(seg.end),
                    words=tuple(words),
                    confidence=avg_conf,
                )
            )
        return Transcript(
            segments=tuple(segments),
            language=language,
            source_path=wav_path,
        )


def create_asr_backend(
    name: str = "faster-whisper",
    *,
    model: WhisperModel | str = "small",
    device: DeviceChoice = "auto",
    compute_type: str = "default",
    download_root: Path | None = None,
) -> FasterWhisperBackend:
    """Factory for ASR backends (extensible for WhisperX / Parakeet later)."""
    if name in {"faster-whisper", "whisper"}:
        return FasterWhisperBackend(
            model=model,
            device=device,
            compute_type=compute_type,
            download_root=download_root,
        )
    raise ValueError(
        f"Unknown ASR backend {name!r}. "
        "Supported: faster-whisper (WhisperX / Parakeet planned)."
    )
