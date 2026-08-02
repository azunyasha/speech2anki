"""Resolve user input into a local media path + SourceInfo."""

from __future__ import annotations

from pathlib import Path

from speech2anki.audio.extractor import SUPPORTED_EXTENSIONS
from speech2anki.cards.models import SourceInfo
from speech2anki.downloader.youtube import download_media, is_url
from speech2anki.utils.paths import work_dir

VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".webm"}


def resolve_input(source: str, *, work: Path | None = None) -> SourceInfo:
    """
    Accept a local path or URL and return SourceInfo pointing at a local file.
    """
    work = work or work_dir()
    if is_url(source):
        path, title = download_media(source, output_dir=work)
        return SourceInfo(
            title=title,
            ref=source,
            path=path,
            is_video=path.suffix.lower() in VIDEO_EXTENSIONS,
        )

    path = Path(source).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Input not found: {path}")
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported input type {path.suffix!r}. "
            f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )
    return SourceInfo(
        title=path.stem,
        ref=str(path),
        path=path,
        is_video=path.suffix.lower() in VIDEO_EXTENSIONS,
    )
