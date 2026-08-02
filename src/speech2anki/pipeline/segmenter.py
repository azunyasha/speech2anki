"""Sentence segmentation helpers."""

from __future__ import annotations

import re

from speech2anki.cards.models import Transcript, TranscriptSegment

_SENTENCE_END = re.compile(r"(?<=[。！？!?])")


def segment_sentences(transcript: Transcript) -> Transcript:
    """
    Ensure transcript segments are sentence-sized.

    If ASR already produced reasonable segments, keep them.
    Otherwise split on Japanese/ASCII sentence terminators.
    """
    refined: list[TranscriptSegment] = []
    for seg in transcript.segments:
        text = seg.text.strip()
        if not text:
            continue
        parts = [p.strip() for p in _SENTENCE_END.split(text) if p and p.strip()]
        if len(parts) <= 1:
            refined.append(
                TranscriptSegment(
                    text=text,
                    start=seg.start,
                    end=seg.end,
                    words=seg.words,
                    confidence=seg.confidence,
                )
            )
            continue
        duration = max(seg.end - seg.start, 0.0)
        total_chars = sum(len(p) for p in parts) or 1
        cursor = seg.start
        char_offset = 0
        for part in parts:
            frac = len(part) / total_chars
            part_end = cursor + duration * frac
            # Slice words that fall into this span when available.
            words = tuple(
                w
                for w in seg.words
                if w.start >= cursor - 0.05 and w.end <= part_end + 0.05
            )
            refined.append(
                TranscriptSegment(
                    text=part,
                    start=cursor,
                    end=part_end,
                    words=words,
                    confidence=seg.confidence,
                )
            )
            cursor = part_end
            char_offset += len(part)
    return Transcript(
        segments=tuple(refined),
        language=transcript.language,
        source_path=transcript.source_path,
    )
