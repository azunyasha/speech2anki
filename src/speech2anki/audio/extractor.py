"""FFmpeg-based audio extraction to 16 kHz mono WAV."""

from __future__ import annotations

import shutil
import subprocess
import uuid
from pathlib import Path

from speech2anki.utils.logging import get_logger
from speech2anki.utils.paths import work_dir

logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = {
    ".mp4",
    ".mkv",
    ".avi",
    ".mp3",
    ".wav",
    ".flac",
    ".ogg",
    ".m4a",
    ".webm",
}


class FFmpegNotFoundError(RuntimeError):
    """Raised when the ffmpeg binary is not on PATH."""


def find_ffmpeg() -> str:
    """Locate the ffmpeg executable."""
    path = shutil.which("ffmpeg")
    if not path:
        raise FFmpegNotFoundError(
            "FFmpeg was not found on PATH. Install FFmpeg and ensure "
            "`ffmpeg` is available in your shell."
        )
    return path


def extract_wav(
    source: Path,
    *,
    output_dir: Path | None = None,
    sample_rate: int = 16_000,
) -> Path:
    """Convert any supported media file to 16 kHz mono WAV."""
    source = source.resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Media file not found: {source}")

    if source.suffix.lower() == ".wav" and _is_already_target_wav(source, sample_rate):
        return source

    out_dir = output_dir or work_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{source.stem}_{uuid.uuid4().hex[:8]}.wav"

    ffmpeg = find_ffmpeg()
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        str(out_path),
    ]
    logger.info("Extracting WAV via FFmpeg: %s", source.name)
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg failed for {source}:\n{result.stderr[-2000:]}")
    return out_path


def _is_already_target_wav(path: Path, sample_rate: int) -> bool:
    """Best-effort check; always re-encode if ffprobe is unavailable."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return False
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-select_streams",
        "a:0",
        "-show_entries",
        "stream=sample_rate,channels",
        "-of",
        "csv=p=0",
        str(path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return False
    line = result.stdout.strip()
    parts = line.split(",")
    if len(parts) < 2:
        return False
    try:
        rate = int(parts[0])
        channels = int(parts[1])
    except ValueError:
        return False
    return rate == sample_rate and channels == 1
