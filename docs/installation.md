# Installation

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- FFmpeg available as `ffmpeg` on your `PATH`
- Optional: CUDA-capable GPU for Faster-Whisper

### Windows

Install FFmpeg via [winget](https://winget.run/), [chocolatey](https://chocolatey.org/), or a static build, then confirm:

```powershell
ffmpeg -version
```

### Linux

```bash
sudo apt install ffmpeg   # Debian/Ubuntu
# or
sudo dnf install ffmpeg   # Fedora
```

## Install speech2anki

```bash
git clone https://github.com/azunyasha/speech2anki.git
cd speech2anki
uv sync
uv run speech2anki init-db --seed
```

## Lexicon data

`init-db --seed` loads a tiny demo lexicon suitable for tests. For real mining, import full datasets:

| Dataset | Script flag | Notes |
|---------|-------------|-------|
| JMdict | `--jmdict` | JSON list of `{lemma, reading, pos, gloss_en}` |
| JLPT | `--jlpt` | CSV `lemma,reading,level` |
| Frequency | `--frequency` | CSV `lemma,rank,count` (e.g. BCCWJ-derived) |
| KANJIDIC | `--kanjidic` | JSON kanji entries |

```bash
uv run python scripts/import_lexicon.py --db ~/.local/share/speech2anki/db/lexicon.sqlite3 \
  --jmdict jmdict.json --jlpt jlpt.csv --frequency freq.csv --kanjidic kanjidic.json
```

Whisper models download once into the cache (`platformdirs` user cache / `speech2anki/models`) on first use of each model size.
