"""JMdict lookup service."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from speech2anki.dictionary.schema import connect
from speech2anki.utils.paths import default_db_path


@dataclass(frozen=True, slots=True)
class DictionaryEntry:
    """A single dictionary hit."""

    lemma: str
    reading: str | None
    pos: str | None
    gloss_en: str


class JMdictDictionary:
    """Local JMdict lookup via SQLite."""

    name = "jmdict"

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

    def lookup(self, lemma: str) -> list[DictionaryEntry]:
        """Look up English glosses for a lemma."""
        conn = self._get_conn()
        rows = conn.execute(
            """
            SELECT lemma, reading, pos, gloss_en
            FROM jmdict_entries
            WHERE lemma = ?
            ORDER BY id
            LIMIT 10
            """,
            (lemma,),
        ).fetchall()
        return [
            DictionaryEntry(
                lemma=row["lemma"],
                reading=row["reading"],
                pos=row["pos"],
                gloss_en=row["gloss_en"],
            )
            for row in rows
        ]

    def best_meaning(self, lemma: str) -> str | None:
        """Return the first gloss, or None."""
        hits = self.lookup(lemma)
        if not hits:
            return None
        return hits[0].gloss_en

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
