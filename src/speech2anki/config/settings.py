"""Application settings loaded from TOML."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from speech2anki.utils.paths import config_path, default_db_path, models_dir

WhisperModel = Literal[
    "tiny",
    "base",
    "small",
    "medium",
    "large-v3",
    "large-v3-turbo",
]
DeviceChoice = Literal["cpu", "cuda", "auto"]
ExportFormat = Literal["apkg", "csv", "json"]
JlptLevel = Literal["N5", "N4", "N3", "N2", "N1"]


class FilterSettings(BaseModel):
    """Vocabulary filtering options."""

    jlpt: list[JlptLevel] | None = None
    max_frequency_rank: int | None = None
    include_pos: list[str] | None = None
    exclude_pos: list[str] | None = None
    ignore_proper_nouns: bool = True
    known_words_file: Path | None = None
    min_occurrences: int = 1
    dedupe: bool = True
    min_confidence: float = 0.0


class AsrSettings(BaseModel):
    """Speech recognition settings."""

    model: WhisperModel = "small"
    device: DeviceChoice = "auto"
    compute_type: str = "default"
    language: str = "ja"
    model_cache_dir: Path = Field(default_factory=models_dir)


def _default_export_formats() -> list[ExportFormat]:
    return ["apkg"]


class PipelineSettings(BaseModel):
    """End-to-end pipeline settings."""

    asr: AsrSettings = Field(default_factory=AsrSettings)
    filters: FilterSettings = Field(default_factory=FilterSettings)
    export_formats: list[ExportFormat] = Field(default_factory=_default_export_formats)
    output_dir: Path = Field(default_factory=lambda: Path.cwd() / "output")
    db_path: Path = Field(default_factory=default_db_path)
    keep_work_files: bool = False
    log_level: str = "INFO"


DEFAULT_CONFIG_TOML = """\
# speech2anki configuration
# Location: see `speech2anki config path`

[asr]
model = "small"
device = "auto"
# compute_type = "default"  # int8, float16, float32, ...
language = "ja"

[filters]
ignore_proper_nouns = true
min_occurrences = 1
dedupe = true
min_confidence = 0.0
# jlpt = ["N5", "N4", "N3"]
# max_frequency_rank = 10000
# known_words_file = "/path/to/known.txt"

[pipeline]
export_formats = ["apkg"]
# output_dir = "./output"
keep_work_files = false
log_level = "INFO"
"""


def _merge_dict(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge_dict(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_settings(path: Path | None = None) -> PipelineSettings:
    """Load settings from TOML, falling back to defaults."""
    cfg_file = path or config_path()
    data: dict[str, Any] = {}
    if cfg_file.is_file():
        with cfg_file.open("rb") as fh:
            raw = tomllib.load(fh)
        asr = raw.get("asr", {})
        filters = raw.get("filters", {})
        pipeline = raw.get("pipeline", {})
        data = {
            "asr": asr,
            "filters": filters,
            "export_formats": pipeline.get(
                "export_formats", PipelineSettings().export_formats
            ),
            "output_dir": pipeline.get("output_dir", PipelineSettings().output_dir),
            "db_path": pipeline.get("db_path", PipelineSettings().db_path),
            "keep_work_files": pipeline.get("keep_work_files", False),
            "log_level": pipeline.get("log_level", "INFO"),
        }
    return PipelineSettings.model_validate(data)


def ensure_default_config(path: Path | None = None) -> Path:
    """Write a default config.toml if missing; return its path."""
    cfg_file = path or config_path()
    if not cfg_file.is_file():
        cfg_file.parent.mkdir(parents=True, exist_ok=True)
        cfg_file.write_text(DEFAULT_CONFIG_TOML, encoding="utf-8")
    return cfg_file
