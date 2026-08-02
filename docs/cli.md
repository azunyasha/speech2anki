# CLI

Entry point: `speech2anki` (Typer).

## Commands

### Mine vocabulary

Bare paths/URLs are accepted and routed to `run`:

```bash
speech2anki anime.mp4 --jlpt N2 --model large-v3 --device cuda --export apkg
speech2anki podcast.mp3 -e csv -e json -o ./out
speech2anki "https://www.youtube.com/watch?v=..."
```

Useful options:

| Option | Meaning |
|--------|---------|
| `--model` | tiny, base, small, medium, large-v3, large-v3-turbo |
| `--device` | auto, cpu, cuda |
| `--jlpt` | Filter to level(s) |
| `--export` | apkg, csv, json (repeatable) |
| `--known-words` | Skip lemmas listed in a file |
| `--min-occurrences` | Occurrence threshold |
| `--min-confidence` | ASR confidence floor |
| `--ankiconnect` | Upload to Anki via AnkiConnect |

### Database

```bash
speech2anki init-db --seed
```

### Config

```bash
speech2anki config path
speech2anki config show
```

### GUI

```bash
speech2anki gui
```
