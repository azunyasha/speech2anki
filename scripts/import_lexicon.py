#!/usr/bin/env python3
"""Import sample / bundled seed lexicon data into the SQLite database.

For production use, point --jmdict / --jlpt / --frequency at full datasets.
This script always ensures the schema exists and can load a small demo seed
so the app works out of the box for tests and first-run demos.
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

# Allow running without install.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from speech2anki.dictionary.schema import init_schema  # noqa: E402
from speech2anki.utils.paths import default_db_path  # noqa: E402

SEED_DIR = ROOT / "examples" / "seed_data"


def import_jmdict_json(conn: sqlite3.Connection, path: Path) -> int:
    """Import JMdict-like JSON list: [{lemma, reading, pos, gloss_en}, ...]."""
    data = json.loads(path.read_text(encoding="utf-8"))
    count = 0
    for row in data:
        conn.execute(
            """
            INSERT INTO jmdict_entries (lemma, reading, pos, gloss_en)
            VALUES (?, ?, ?, ?)
            """,
            (
                row["lemma"],
                row.get("reading"),
                row.get("pos"),
                row["gloss_en"],
            ),
        )
        count += 1
    return count


def import_jlpt_csv(conn: sqlite3.Connection, path: Path) -> int:
    """CSV columns: lemma,reading,level."""
    count = 0
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            conn.execute(
                """
                INSERT OR REPLACE INTO jlpt_vocab (lemma, reading, level)
                VALUES (?, ?, ?)
                """,
                (row["lemma"], row.get("reading") or None, row["level"]),
            )
            count += 1
    return count


def import_frequency_csv(conn: sqlite3.Connection, path: Path) -> int:
    """CSV columns: lemma,rank,count."""
    count = 0
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            conn.execute(
                """
                INSERT OR REPLACE INTO frequency (lemma, rank, count)
                VALUES (?, ?, ?)
                """,
                (
                    row["lemma"],
                    int(row["rank"]),
                    int(row["count"]) if row.get("count") else None,
                ),
            )
            count += 1
    return count


def import_kanjidic_json(conn: sqlite3.Connection, path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    count = 0
    for row in data:
        conn.execute(
            """
            INSERT OR REPLACE INTO kanjidic
                (literal, meanings_en, on_readings, kun_readings, stroke_count)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                row["literal"],
                row.get("meanings_en"),
                row.get("on_readings"),
                row.get("kun_readings"),
                row.get("stroke_count"),
            ),
        )
        count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="SQLite path (default: platform user data dir)",
    )
    parser.add_argument("--jmdict", type=Path, help="JMdict JSON file")
    parser.add_argument("--jlpt", type=Path, help="JLPT CSV file")
    parser.add_argument("--frequency", type=Path, help="Frequency CSV file")
    parser.add_argument("--kanjidic", type=Path, help="KANJIDIC JSON file")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Load bundled example seed data from examples/seed_data",
    )
    args = parser.parse_args()

    db_path = args.db or default_db_path()
    conn = init_schema(db_path)
    total = 0

    if args.seed:
        jmdict = SEED_DIR / "jmdict_seed.json"
        jlpt = SEED_DIR / "jlpt_seed.csv"
        freq = SEED_DIR / "frequency_seed.csv"
        kanji = SEED_DIR / "kanjidic_seed.json"
        if jmdict.is_file():
            total += import_jmdict_json(conn, jmdict)
        if jlpt.is_file():
            total += import_jlpt_csv(conn, jlpt)
        if freq.is_file():
            total += import_frequency_csv(conn, freq)
        if kanji.is_file():
            total += import_kanjidic_json(conn, kanji)

    if args.jmdict:
        total += import_jmdict_json(conn, args.jmdict)
    if args.jlpt:
        total += import_jlpt_csv(conn, args.jlpt)
    if args.frequency:
        total += import_frequency_csv(conn, args.frequency)
    if args.kanjidic:
        total += import_kanjidic_json(conn, args.kanjidic)

    conn.execute(
        "INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)",
        ("last_import", str(total)),
    )
    conn.commit()
    conn.close()
    print(f"Imported {total} rows into {db_path}")


if __name__ == "__main__":
    main()
