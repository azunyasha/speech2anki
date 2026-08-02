"""fugashi / MeCab fallback tokenizer."""

from __future__ import annotations

from speech2anki.cards.models import Token, Transcript
from speech2anki.utils.logging import get_logger

logger = get_logger(__name__)


class FugashiTokenizer:
    """Japanese tokenizer powered by fugashi + unidic-lite (optional extra)."""

    name = "fugashi"

    def __init__(self) -> None:
        try:
            import fugashi
        except ImportError as exc:  # pragma: no cover
            raise ImportError(
                "fugashi is not installed. Install with: "
                "pip install 'speech2anki[mecab]'"
            ) from exc
        self._tagger = fugashi.Tagger()

    def tokenize_text(self, text: str) -> list[Token]:
        if not text.strip():
            return []
        tokens: list[Token] = []
        for word in self._tagger(text):
            feature = word.feature
            pos = getattr(feature, "pos1", None) or "UNK"
            lemma = getattr(feature, "lemma", None) or word.surface
            reading = getattr(feature, "kana", None) or word.surface
            if lemma in {"*", ""}:
                lemma = word.surface
            tokens.append(
                Token(
                    surface=word.surface,
                    lemma=str(lemma),
                    reading=str(reading),
                    pos=str(pos),
                )
            )
        return tokens

    def tokenize_transcript(self, transcript: Transcript) -> list[Token]:
        results: list[Token] = []
        for segment in transcript.segments:
            base_tokens = self.tokenize_text(segment.text)
            n = len(base_tokens) or 1
            duration = max(segment.end - segment.start, 0.0)
            for i, tok in enumerate(base_tokens):
                start = segment.start + (duration * i / n)
                end = segment.start + (duration * (i + 1) / n)
                results.append(
                    Token(
                        surface=tok.surface,
                        lemma=tok.lemma,
                        reading=tok.reading,
                        pos=tok.pos,
                        start=start,
                        end=end,
                        confidence=segment.confidence,
                        sentence=segment.text,
                    )
                )
        return results
