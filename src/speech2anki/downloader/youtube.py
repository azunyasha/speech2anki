"""YouTube / URL downloader via yt-dlp."""

from __future__ import annotations

import re
from pathlib import Path

from speech2anki.utils.logging import get_logger
from speech2anki.utils.paths import work_dir

logger = get_logger(__name__)

_URL_RE = re.compile(r"^https?://", re.IGNORECASE)


def is_url(value: str) -> bool:
    """Return True if value looks like an HTTP(S) URL."""
    return bool(_URL_RE.match(value.strip()))


def download_media(url: str, *, output_dir: Path | None = None) -> tuple[Path, str]:
    """
    Download media from a URL (YouTube etc.) via yt-dlp.

    Returns (local_path, title).
    """
    import yt_dlp

    out_dir = output_dir or work_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(out_dir / "%(id)s.%(ext)s")

    ydl_opts: dict[str, object] = {
        "outtmpl": outtmpl,
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
    }

    logger.info("Downloading: %s", url)
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        if info is None:
            raise RuntimeError(f"yt-dlp returned no info for {url}")
        if "entries" in info:
            entries = list(info["entries"] or [])
            if not entries:
                raise RuntimeError(f"No entries found for playlist URL: {url}")
            info = entries[0]
        title = str(info.get("title") or info.get("id") or "download")
        prepared = Path(ydl.prepare_filename(info))
        if prepared.is_file():
            return prepared, title
        # Extension may differ after postprocessing.
        stem = prepared.with_suffix("")
        matches = list(stem.parent.glob(stem.name + ".*"))
        if matches:
            return matches[0], title
        raise FileNotFoundError(f"Downloaded file not found for {url}")
