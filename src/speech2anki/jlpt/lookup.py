"""JLPT level lookup."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from speech2anki.dictionary.schema import connect
from speech2anki.utils.paths import default_db_path

JLPT_ORDER = {"N5": 5, "N4": 4, "N3": 3, "N2": 2, "N1": 1}


class JlptLookup:
    """Look up JLPT vocabulary levels from the local SQLite DB."""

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

    def level(self, lemma: str) -> str | None:
        """Return the easiest (highest N-number) JLPT level for a lemma."""
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT level FROM jlpt_vocab WHERE lemma = ?",
            (lemma,),
        ).fetchall()
        if not rows:
            return None
        levels = [str(r["level"]) for r in rows]
        return max(levels, key=lambda lv: JLPT_ORDER.get(lv, 0))

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
