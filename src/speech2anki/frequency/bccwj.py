"""Frequency rank lookup (BCCWJ or equivalent)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from speech2anki.dictionary.schema import connect
from speech2anki.utils.paths import default_db_path


class FrequencyLookup:
    """Look up word frequency ranks from the local SQLite DB."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or default_db_path()
        self._conn: sqlite3.Connection | None = None

    def _get_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            if not self.db_path.is_file():
                raise FileNotFoundError(
                    f"Lexicon database not found at {self.db_path}. "
                    "Run `speech2anki init-db` first."
                )
            self._conn = connect(self.db_path)
        return self._conn

    def rank(self, lemma: str) -> int | None:
        """Return frequency rank (1 = most frequent) or None."""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT rank FROM frequency WHERE lemma = ?",
            (lemma,),
        ).fetchone()
        return int(row["rank"]) if row else None

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
