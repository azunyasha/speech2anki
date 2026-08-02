"""Typer CLI for speech2anki."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer
from rich.table import Table

from speech2anki import __version__
from speech2anki.config.settings import (
    DeviceChoice,
    FilterSettings,
    JlptLevel,
    WhisperModel,
    ensure_default_config,
    load_settings,
)
from speech2anki.dictionary.schema import init_schema
from speech2anki.pipeline.orchestrator import run_pipeline
from speech2anki.pipeline.progress import ProgressEvent
from speech2anki.utils.logging import get_console, setup_logging
from speech2anki.utils.paths import config_path, default_db_path

app = typer.Typer(
    name="speech2anki",
    help="Turn spoken Japanese into Anki decks — completely offline.",
    add_completion=False,
    no_args_is_help=True,
)
config_app = typer.Typer(help="Configuration helpers.")
app.add_typer(config_app, name="config")


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"speech2anki {__version__}")
        raise typer.Exit()


@app.callback()
def main_callback(
    version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            "-V",
            callback=_version_callback,
            is_eager=True,
            help="Show version and exit.",
        ),
    ] = None,
) -> None:
    """speech2anki root command."""


def _progress_printer(event: ProgressEvent) -> None:
    console = get_console()
    eta = ""
    if event.eta_seconds is not None:
        eta = f" · ETA ~{event.eta_seconds:.0f}s"
    frac = ""
    if event.fraction is not None:
        frac = f" [{event.fraction * 100:5.1f}%]"
    cards = f" · cards={event.cards_so_far}" if event.cards_so_far else ""
    console.print(f"[cyan]{event.stage}[/cyan]{frac}: {event.message}{cards}{eta}")


@app.command("run")
def run_cmd(
    source: Annotated[
        str,
        typer.Argument(help="Local media path or YouTube URL"),
    ],
    model: Annotated[
        WhisperModel | None,
        typer.Option("--model", "-m", help="Faster-Whisper model size"),
    ] = None,
    device: Annotated[
        DeviceChoice | None,
        typer.Option("--device", "-d", help="cpu | cuda | auto"),
    ] = None,
    jlpt: Annotated[
        list[str] | None,
        typer.Option("--jlpt", help="Keep only these JLPT levels (repeatable)"),
    ] = None,
    export: Annotated[
        list[str] | None,
        typer.Option("--export", "-e", help="Export format(s): apkg, csv, json"),
    ] = None,
    output_dir: Annotated[
        Path | None,
        typer.Option("--output-dir", "-o", help="Directory for exports"),
    ] = None,
    max_frequency: Annotated[
        int | None,
        typer.Option("--max-frequency", help="Keep words with rank <= N"),
    ] = None,
    min_occurrences: Annotated[
        int,
        typer.Option("--min-occurrences", help="Minimum times a word must appear"),
    ] = 1,
    known_words: Annotated[
        Path | None,
        typer.Option("--known-words", help="File of known lemmas to skip"),
    ] = None,
    ignore_proper_nouns: Annotated[
        bool,
        typer.Option("--ignore-proper-nouns/--keep-proper-nouns"),
    ] = True,
    min_confidence: Annotated[
        float,
        typer.Option("--min-confidence", help="Minimum ASR word confidence 0-1"),
    ] = 0.0,
    config: Annotated[
        Path | None,
        typer.Option("--config", help="Path to TOML config"),
    ] = None,
    ankiconnect: Annotated[
        bool,
        typer.Option("--ankiconnect", help="Also upload via AnkiConnect"),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v"),
    ] = False,
) -> None:
    """Mine vocabulary from spoken audio and export Anki cards."""
    settings = load_settings(config)
    if verbose:
        settings.log_level = "DEBUG"
    setup_logging(settings.log_level)

    if model:
        settings.asr.model = model
    if device:
        settings.asr.device = device
    if export:
        allowed_export = {"apkg", "csv", "json"}
        bad = [e for e in export if e not in allowed_export]
        if bad:
            raise typer.BadParameter(f"Unknown export format(s): {', '.join(bad)}")
        settings.export_formats = export  # type: ignore[assignment]
    if output_dir:
        settings.output_dir = output_dir

    jlpt_levels: list[JlptLevel] | None = None
    if jlpt:
        allowed_jlpt = {"N5", "N4", "N3", "N2", "N1"}
        normalized = [j.upper() for j in jlpt]
        bad_jlpt = [j for j in normalized if j not in allowed_jlpt]
        if bad_jlpt:
            raise typer.BadParameter(f"Unknown JLPT level(s): {', '.join(bad_jlpt)}")
        jlpt_levels = normalized  # type: ignore[assignment]

    settings.filters = FilterSettings(
        jlpt=jlpt_levels or settings.filters.jlpt,
        max_frequency_rank=(
            max_frequency
            if max_frequency is not None
            else settings.filters.max_frequency_rank
        ),
        include_pos=settings.filters.include_pos,
        exclude_pos=settings.filters.exclude_pos,
        ignore_proper_nouns=ignore_proper_nouns,
        known_words_file=known_words or settings.filters.known_words_file,
        min_occurrences=min_occurrences,
        dedupe=settings.filters.dedupe,
        min_confidence=min_confidence,
    )

    ensure_default_config()
    if not settings.db_path.is_file():
        get_console().print(
            "[yellow]Lexicon DB missing — initializing with seed data.[/yellow]"
        )
        _init_db_with_seed(settings.db_path)

    result = run_pipeline(source, settings, progress=_progress_printer)

    if ankiconnect:
        from speech2anki.exporters.ankiconnect import AnkiConnectClient

        client = AnkiConnectClient()
        client.upload(result.cards)

    console = get_console()
    console.print(f"[green]Generated {len(result.cards)} cards[/green]")
    for path in result.export_paths:
        console.print(f"  → {path}")


@app.command()
def gui() -> None:
    """Launch the desktop GUI."""
    from speech2anki.gui.app import run_gui

    run_gui()


@app.command("init-db")
def init_db(
    db: Annotated[
        Path | None,
        typer.Option("--db", help="SQLite path"),
    ] = None,
    seed: Annotated[
        bool,
        typer.Option("--seed/--no-seed", help="Load example seed lexicon"),
    ] = True,
) -> None:
    """Create the local SQLite lexicon database."""
    setup_logging("INFO")
    db_path = db or default_db_path()
    init_schema(db_path)
    if seed:
        _init_db_with_seed(db_path)
    get_console().print(f"[green]Database ready:[/green] {db_path}")


def _init_db_with_seed(db_path: Path) -> None:
    import subprocess
    import sys

    script = Path(__file__).resolve().parents[3] / "scripts" / "import_lexicon.py"
    if not script.is_file():
        # Installed package: fall back to inline seed import.
        _inline_seed_import(db_path)
        return
    subprocess.run(
        [sys.executable, str(script), "--db", str(db_path), "--seed"],
        check=True,
    )


def _inline_seed_import(db_path: Path) -> None:
    """Minimal seed when scripts/ is unavailable (editable/wheel install)."""

    from speech2anki.dictionary.schema import init_schema

    conn = init_schema(db_path)
    samples = [
        ("日本語", "ニホンゴ", "名詞", "Japanese (language)", "N5", 120),
        ("話す", "ハナス", "動詞", "to talk; to speak", "N5", 200),
        ("聞く", "キク", "動詞", "to hear; to listen", "N5", 250),
        ("勉強", "ベンキョウ", "名詞", "study; diligence", "N5", 400),
        ("今日", "キョウ", "名詞", "today", "N5", 150),
    ]
    for lemma, reading, pos, gloss, jlpt, rank in samples:
        conn.execute(
            "INSERT INTO jmdict_entries (lemma, reading, pos, gloss_en) VALUES (?,?,?,?)",
            (lemma, reading, pos, gloss),
        )
        conn.execute(
            "INSERT OR REPLACE INTO jlpt_vocab (lemma, reading, level) VALUES (?,?,?)",
            (lemma, reading, jlpt),
        )
        conn.execute(
            "INSERT OR REPLACE INTO frequency (lemma, rank, count) VALUES (?,?,?)",
            (lemma, rank, None),
        )
    conn.commit()
    conn.close()


@config_app.command("path")
def config_path_cmd() -> None:
    """Print the default config.toml path."""
    path = ensure_default_config()
    typer.echo(str(path))


@config_app.command("show")
def config_show(
    config: Annotated[Path | None, typer.Option("--config")] = None,
) -> None:
    """Show effective settings."""
    settings = load_settings(config)
    table = Table(title="speech2anki settings")
    table.add_column("Key")
    table.add_column("Value")
    table.add_row("asr.model", settings.asr.model)
    table.add_row("asr.device", settings.asr.device)
    table.add_row("export", ",".join(settings.export_formats))
    table.add_row("output_dir", str(settings.output_dir))
    table.add_row("db_path", str(settings.db_path))
    table.add_row("config_file", str(config or config_path()))
    get_console().print(table)


# Allow `speech2anki video.mp4` by treating unknown as run — Typer needs a default.
# Provide a top-level alias via callback invocation from pyproject script entry.
def main() -> None:
    """CLI entry that also accepts bare `speech2anki <source>`."""
    import sys

    # If first arg looks like a media path/URL and is not a known command, inject `run`.
    known = {
        "run",
        "gui",
        "init-db",
        "config",
        "--help",
        "-h",
        "--version",
        "-V",
    }
    if (
        len(sys.argv) > 1
        and sys.argv[1] not in known
        and not sys.argv[1].startswith("-")
    ):
        sys.argv.insert(1, "run")
    app()


if __name__ == "__main__":  # pragma: no cover
    main()
