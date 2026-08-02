"""Tokenizer protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from speech2anki.cards.models import Token, Transcript


@runtime_checkable
class Tokenizer(Protocol):
    """Replaceable Japanese tokenizer."""

    name: str

    def tokenize_transcript(self, transcript: Transcript) -> list[Token]:
        """Tokenize each transcript segment, preserving timing metadata."""
        ...

    def tokenize_text(self, text: str) -> list[Token]:
        """Tokenize a bare string."""
        ...
