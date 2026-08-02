"""Optional AnkiConnect uploader."""

from __future__ import annotations

from typing import Any

import httpx

from speech2anki.cards.models import Card
from speech2anki.utils.logging import get_logger

logger = get_logger(__name__)

DEFAULT_URL = "http://127.0.0.1:8765"
DECK_NAME = "speech2anki"
MODEL_NAME = "speech2anki Text"


class AnkiConnectClient:
    """Minimal AnkiConnect client for optional direct upload."""

    name = "ankiconnect"

    def __init__(self, url: str = DEFAULT_URL, timeout: float = 10.0) -> None:
        self.url = url
        self.timeout = timeout

    def _invoke(self, action: str, **params: Any) -> Any:
        payload = {"action": action, "version": 6, "params": params}
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(self.url, json=payload)
            response.raise_for_status()
            data = response.json()
        if data.get("error"):
            raise RuntimeError(f"AnkiConnect error: {data['error']}")
        return data.get("result")

    def ping(self) -> bool:
        try:
            self._invoke("version")
            return True
        except Exception:
            return False

    def ensure_model_and_deck(self) -> None:
        names = self._invoke("modelNames") or []
        if MODEL_NAME not in names:
            self._invoke(
                "createModel",
                modelName=MODEL_NAME,
                inOrderFields=[
                    "Word",
                    "Reading",
                    "Meaning",
                    "JLPT",
                    "Frequency",
                    "POS",
                    "Sentence",
                    "Timestamp",
                    "SourceTitle",
                    "SourceRef",
                ],
                cardTemplates=[
                    {
                        "Name": "Recognition",
                        "Front": "{{Word}}",
                        "Back": (
                            "{{Word}}<br>{{Reading}}<br>{{Meaning}}<br>"
                            "{{JLPT}} {{Frequency}} {{POS}}<br>{{Sentence}}"
                        ),
                    }
                ],
            )
        decks = self._invoke("deckNames") or []
        if DECK_NAME not in decks:
            self._invoke("createDeck", deck=DECK_NAME)

    def upload(self, cards: list[Card]) -> int:
        """Upload cards; returns number of notes added."""
        if not self.ping():
            raise RuntimeError(
                "AnkiConnect is not reachable. Start Anki with AnkiConnect installed."
            )
        self.ensure_model_and_deck()
        notes = []
        for card in cards:
            notes.append(
                {
                    "deckName": DECK_NAME,
                    "modelName": MODEL_NAME,
                    "fields": {
                        "Word": card.word,
                        "Reading": card.reading,
                        "Meaning": card.meaning,
                        "JLPT": card.jlpt,
                        "Frequency": card.frequency,
                        "POS": card.pos,
                        "Sentence": card.sentence,
                        "Timestamp": card.timestamp,
                        "SourceTitle": card.source_title,
                        "SourceRef": card.source_ref,
                    },
                    "options": {"allowDuplicate": False},
                    "tags": ["speech2anki"],
                }
            )
        result = self._invoke("addNotes", notes=notes)
        added = sum(1 for n in (result or []) if n is not None)
        logger.info("AnkiConnect uploaded %d / %d notes", added, len(cards))
        return added
