"""SQLite schema and connection helpers for local lexicon data."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jmdict_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lemma TEXT NOT NULL,
    reading TEXT,
    pos TEXT,
    gloss_en TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_jmdict_lemma ON jmdict_entries(lemma);

CREATE TABLE IF NOT EXISTS kanjidic (
    literal TEXT PRIMARY KEY,
    meanings_en TEXT,
    on_readings TEXT,
    kun_readings TEXT,
    stroke_count INTEGER
);

CREATE TABLE IF NOT EXISTS jlpt_vocab (
    lemma TEXT NOT NULL,
    reading TEXT,
    level TEXT NOT NULL,
    PRIMARY KEY (lemma, level)
);
CREATE INDEX IF NOT EXISTS idx_jlpt_lemma ON jlpt_vocab(lemma);

CREATE TABLE IF NOT EXISTS frequency (
    lemma TEXT PRIMARY KEY,
    rank INTEGER NOT NULL,
    count INTEGER
);
CREATE INDEX IF NOT EXISTS idx_frequency_rank ON frequency(rank);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    """Open (and create) the lexicon database."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(db_path: Path) -> sqlite3.Connection:
    """Initialize schema and return an open connection."""
    conn = connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    return conn
