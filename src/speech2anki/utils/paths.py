"""Filesystem path helpers for speech2anki caches and data."""

from __future__ import annotations

from pathlib import Path

from platformdirs import user_cache_dir, user_config_dir, user_data_dir

APP_NAME = "speech2anki"
APP_AUTHOR = "speech2anki"


def config_dir() -> Path:
    """Return the user config directory (contains config.toml)."""
    path = Path(user_config_dir(APP_NAME, APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path


def data_dir() -> Path:
    """Return the user data directory (SQLite DBs, etc.)."""
    path = Path(user_data_dir(APP_NAME, APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path


def cache_dir() -> Path:
    """Return the user cache directory."""
    path = Path(user_cache_dir(APP_NAME, APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path


def models_dir() -> Path:
    """Return the Faster-Whisper model cache directory."""
    path = cache_dir() / "models"
    path.mkdir(parents=True, exist_ok=True)
    return path


def db_dir() -> Path:
    """Return the directory for local SQLite databases."""
    path = data_dir() / "db"
    path.mkdir(parents=True, exist_ok=True)
    return path


def work_dir() -> Path:
    """Return a scratch directory for intermediate media files."""
    path = cache_dir() / "work"
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_path() -> Path:
    """Return the path to the default TOML config file."""
    return config_dir() / "config.toml"


def default_db_path() -> Path:
    """Return the path to the main lexicon SQLite database."""
    return db_dir() / "lexicon.sqlite3"
