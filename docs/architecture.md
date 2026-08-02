# Architecture

## Pipeline

```mermaid
flowchart TD
  Input[InputResolver] --> Download[Downloader yt-dlp]
  Download --> Extract[AudioExtractor FFmpeg]
  Extract --> ASR[ASRBackend Protocol]
  ASR --> Segment[SentenceSegmenter]
  Segment --> Tokenize[Tokenizer Protocol]
  Tokenize --> Enrich[Dictionary Frequency JLPT]
  Enrich --> Filter[CardFilters]
  Filter --> Cards[CardBuilder text only]
  Cards --> Export[Exporter Protocol]
```

## Packages

| Package | Role |
|---------|------|
| `audio` | FFmpeg WAV extraction |
| `downloader` | yt-dlp YouTube/URL download |
| `asr` | `ASRBackend` + Faster-Whisper |
| `tokenizer` | `Tokenizer` + Sudachi / fugashi |
| `dictionary` / `frequency` / `jlpt` | SQLite lookups |
| `cards` | Models, filters, text card builder |
| `exporters` | APKG / CSV / JSON / AnkiConnect |
| `pipeline` | Orchestrator + progress |
| `cli` / `gui` | User interfaces |
| `config` | TOML settings |

## Extension points

Replace backends without changing `PipelineOrchestrator`:

1. **ASR** — implement `ASRBackend.transcribe`, register in `create_asr_backend` (WhisperX, Parakeet, …).
2. **Tokenizer** — implement `Tokenizer`, extend `create_tokenizer`.
3. **Exporter** — implement `Exporter`, register in `get_exporter`.
4. **Future miners** (OCR, EPUB, PDF) — add new input resolvers that still emit `Transcript` or `list[Token]`.

## Data locations

Resolved via `platformdirs`:

- Config: user config dir / `config.toml`
- DB: user data dir / `db/lexicon.sqlite3`
- Models: user cache dir / `models`
- Work files: user cache dir / `work`
