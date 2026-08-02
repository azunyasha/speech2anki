# speech2anki

**Turn spoken Japanese into Anki decks — completely offline.**

Mine vocabulary from spoken audio (YouTube, podcasts, anime, audiobooks), run local speech recognition, enrich with local dictionaries, and export text-only Anki cards.

## Features

- **100% offline** after model + lexicon install (no cloud APIs)
- Inputs: YouTube URL, MP4, MKV, AVI, MP3, WAV, FLAC, OGG
- ASR: [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) (CUDA or CPU)
- Japanese NLP: SudachiPy (fugashi/MeCab fallback)
- Local SQLite: JMdict, KANJIDIC, JLPT, frequency lists
- Exports: APKG, CSV, JSON (+ optional AnkiConnect)
- CLI (Typer) and desktop GUI (PySide6)
- Modular pipeline — swap ASR / tokenizer / exporters without rewriting orchestration

## Architecture

```text
Input → Download? → FFmpeg WAV → Faster-Whisper → Sentences
     → Sudachi → Dictionary / Frequency / JLPT → Filters → Text cards → Export
```

See [docs/architecture.md](docs/architecture.md) for the module map and extension points.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- [FFmpeg](https://ffmpeg.org/) on `PATH`
- Optional: NVIDIA GPU + CUDA for faster ASR

## Installation

```bash
git clone https://github.com/azunyasha/speech2anki.git
cd speech2anki
uv sync
```

Initialize the local lexicon (ships with a small demo seed; replace with full datasets for real use):

```bash
uv run speech2anki init-db --seed
```

Import full dictionaries when you have them:

```bash
uv run python scripts/import_lexicon.py --jmdict path/to/jmdict.json --jlpt jlpt.csv --frequency freq.csv
```

## Quick start (CLI)

```bash
uv run speech2anki video.mp4
uv run speech2anki podcast.mp3 --jlpt N2 --model large-v3 --device cuda --export apkg
uv run speech2anki "https://www.youtube.com/watch?v=..." --export csv --export json
```

## GUI

```bash
uv run speech2anki gui
```

Select input, model, JLPT filter, and output directory, then **Generate**. Progress, stage, ETA, and card count are shown live.

## Configuration

Default config is created on first use:

```bash
uv run speech2anki config path
uv run speech2anki config show
```

TOML keys cover ASR model/device, filters, export formats, and paths. Models cache under `~/.cache/speech2anki/models` (platform-specific via `platformdirs`).

## Card fields (text only)

| Field | Description |
|-------|-------------|
| Word | Lemma |
| Reading | Reading form |
| Meaning | English gloss (JMdict) |
| JLPT | JLPT level if known |
| Frequency | Rank |
| POS | Part of speech |
| Sentence | Example from transcript |
| Timestamp | Position in source |
| Source title / ref | Title and URL or filename |

## Development

```bash
uv sync
uv run pre-commit install
uv run pytest
uv run ruff check src tests
uv run black --check src tests
uv run mypy
```

Docs:

```bash
uv run mkdocs serve
```

## Roadmap

See [docs/roadmap.md](docs/roadmap.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
