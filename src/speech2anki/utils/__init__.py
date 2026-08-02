"""Shared utility exports."""

from speech2anki.utils.logging import get_console, get_logger, setup_logging
from speech2anki.utils.paths import (
    cache_dir,
    config_dir,
    config_path,
    data_dir,
    db_dir,
    default_db_path,
    models_dir,
    work_dir,
)

__all__ = [
    "cache_dir",
    "config_dir",
    "config_path",
    "data_dir",
    "db_dir",
    "default_db_path",
    "get_console",
    "get_logger",
    "models_dir",
    "setup_logging",
    "work_dir",
]
