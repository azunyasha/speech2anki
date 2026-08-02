"""Enrich tokens with dictionary / frequency / JLPT data."""

from __future__ import annotations

from collections.abc import Sequence

from speech2anki.cards.models import EnrichedLemma, Token
from speech2anki.dictionary.jmdict import JMdictDictionary
from speech2anki.frequency.bccwj import FrequencyLookup
from speech2anki.jlpt.lookup import JlptLookup
from speech2anki.utils.logging import get_logger

logger = get_logger(__name__)


class Enricher:
    """Attach dictionary metadata to tokens."""

    def __init__(
        self,
        dictionary: JMdictDictionary,
        frequency: FrequencyLookup,
        jlpt: JlptLookup,
    ) -> None:
        self.dictionary = dictionary
        self.frequency = frequency
        self.jlpt = jlpt

    def enrich(self, tokens: Sequence[Token]) -> list[EnrichedLemma]:
        results: list[EnrichedLemma] = []
        for tok in tokens:
            meaning = self.dictionary.best_meaning(tok.lemma)
            # Also try surface form if lemma miss.
            if meaning is None and tok.surface != tok.lemma:
                meaning = self.dictionary.best_meaning(tok.surface)
            results.append(
                EnrichedLemma(
                    token=tok,
                    meaning=meaning,
                    jlpt=self.jlpt.level(tok.lemma),
                    frequency_rank=self.frequency.rank(tok.lemma),
                )
            )
        logger.info("Enriched %d tokens", len(results))
        return results
