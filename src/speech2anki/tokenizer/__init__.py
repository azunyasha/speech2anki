"""Tokenizer package with factory."""

from __future__ import annotations

from speech2anki.tokenizer.base import Tokenizer
from speech2anki.tokenizer.sudachi import SudachiTokenizer
from speech2anki.utils.logging import get_logger

logger = get_logger(__name__)


def create_tokenizer(name: str = "sudachi") -> Tokenizer:
    """Create a tokenizer, falling back to fugashi if Sudachi fails."""
    if name == "fugashi":
        from speech2anki.tokenizer.fugashi_fallback import FugashiTokenizer

        return FugashiTokenizer()
    if name in {"sudachi", "auto"}:
        try:
            return SudachiTokenizer()
        except Exception as exc:
            if name == "sudachi":
                raise
            logger.warning("Sudachi unavailable (%s); trying fugashi", exc)
            from speech2anki.tokenizer.fugashi_fallback import FugashiTokenizer

            return FugashiTokenizer()
    raise ValueError(f"Unknown tokenizer {name!r}")


__all__ = ["SudachiTokenizer", "Tokenizer", "create_tokenizer"]
