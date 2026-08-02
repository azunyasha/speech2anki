"""Pipeline progress reporting."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic


@dataclass(slots=True)
class ProgressEvent:
    """A progress update from the pipeline."""

    stage: str
    message: str
    fraction: float | None = None  # 0.0-1.0
    cards_so_far: int = 0
    eta_seconds: float | None = None


ProgressCallback = Callable[[ProgressEvent], None]


class ProgressTracker:
    """Track stage timing and emit progress events."""

    def __init__(self, callback: ProgressCallback | None = None) -> None:
        self.callback = callback
        self._started = monotonic()
        self._stage_started = self._started
        self.current_stage = "init"

    def stage(self, name: str, message: str, *, fraction: float | None = None) -> None:
        self.current_stage = name
        self._stage_started = monotonic()
        self.emit(name, message, fraction=fraction)

    def emit(
        self,
        stage: str,
        message: str,
        *,
        fraction: float | None = None,
        cards_so_far: int = 0,
    ) -> None:
        eta = None
        if fraction and fraction > 0.05:
            elapsed = monotonic() - self._started
            eta = elapsed * (1.0 - fraction) / fraction
        event = ProgressEvent(
            stage=stage,
            message=message,
            fraction=fraction,
            cards_so_far=cards_so_far,
            eta_seconds=eta,
        )
        if self.callback is not None:
            self.callback(event)
