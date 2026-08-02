# Contributing to speech2anki

Thanks for helping improve speech2anki.

## Principles

- Keep the pipeline **offline-first** after install (no new cloud ASR/MT APIs).
- Prefer **Protocol-based** backends so stages stay replaceable.
- Match existing style: typed Python 3.12+, Ruff + Black + mypy.

## Setup

```bash
uv sync
uv run pre-commit install
uv run speech2anki init-db --seed
```

## Workflow

1. Open an issue or pick an existing one.
2. Branch from `main`: `git checkout -b feature/your-change`
3. Add tests for behavior changes.
4. Run `uv run pytest`, `ruff`, `black`, and `mypy`.
5. Open a PR using the pull request template.

## Architecture notes

- New ASR engines: implement `ASRBackend` in `speech2anki.asr` and register in `create_asr_backend`.
- New tokenizers: implement `Tokenizer` and extend `create_tokenizer`.
- New exporters: implement `Exporter` and register in `exporters.get_exporter`.
- Do not couple the orchestrator to concrete backends.

## Data imports

Full JMdict / JLPT / frequency dumps are **not** vendored. Use `scripts/import_lexicon.py` and document license/source in your PR if you add new importers.

## Code of conduct

Be respectful. Assume good intent. Harassment is not tolerated.
