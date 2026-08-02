"""SudachiPy tokenizer backend."""

from __future__ import annotations

from speech2anki.cards.models import Token, Transcript
from speech2anki.utils.logging import get_logger

logger = get_logger(__name__)

# Sudachi POS that map to "ignore as content word" decisions live in filters.
CONTENT_POS_PREFIXES = ("名詞", "動詞", "形容詞", "副詞", "形状詞")


class SudachiTokenizer:
    """Japanese tokenizer powered by SudachiPy."""

    name = "sudachi"

    def __init__(self, mode: str = "C") -> None:
        from sudachipy import Dictionary, SplitMode

        self._tokenizer = Dictionary().create()
        mode_map = {
            "A": SplitMode.A,
            "B": SplitMode.B,
            "C": SplitMode.C,
        }
        self._mode = mode_map.get(mode.upper(), SplitMode.C)

    def tokenize_text(self, text: str) -> list[Token]:
        if not text.strip():
            return []
        tokens: list[Token] = []
        for morpheme in self._tokenizer.tokenize(text, self._mode):
            pos_tuple = morpheme.part_of_speech()
            pos = pos_tuple[0] if pos_tuple else "UNK"
            reading = morpheme.reading_form() or morpheme.surface()
            lemma = morpheme.dictionary_form() or morpheme.surface()
            tokens.append(
                Token(
                    surface=morpheme.surface(),
                    lemma=lemma,
                    reading=reading,
                    pos=pos,
                )
            )
        return tokens

    def tokenize_transcript(self, transcript: Transcript) -> list[Token]:
        results: list[Token] = []
        for segment in transcript.segments:
            base_tokens = self.tokenize_text(segment.text)
            # Approximate timing: distribute evenly across segment if no word align.
            n = len(base_tokens) or 1
            duration = max(segment.end - segment.start, 0.0)
            for i, tok in enumerate(base_tokens):
                start = segment.start + (duration * i / n)
                end = segment.start + (duration * (i + 1) / n)
                conf = segment.confidence
                if segment.words and i < len(segment.words):
                    w = segment.words[i]
                    start, end, conf = w.start, w.end, w.confidence
                results.append(
                    Token(
                        surface=tok.surface,
                        lemma=tok.lemma,
                        reading=tok.reading,
                        pos=tok.pos,
                        start=start,
                        end=end,
                        confidence=conf,
                        sentence=segment.text,
                    )
                )
        return results
