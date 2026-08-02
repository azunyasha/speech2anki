"""Rich-based logging setup."""

from __future__ import annotations

import logging
from typing import Literal

from rich.console import Console
from rich.logging import RichHandler

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

_console = Console(stderr=True)
_configured = False


def get_console() -> Console:
    """Return the shared Rich console used for logging and progress."""
    return _console


def setup_logging(level: LogLevel | str = "INFO") -> None:
    """Configure root logging with a Rich handler (idempotent)."""
    global _configured
    numeric = getattr(logging, str(level).upper(), logging.INFO)
    root = logging.getLogger()
    if _configured:
        root.setLevel(numeric)
        return

    handler = RichHandler(
        console=_console,
        show_time=True,
        show_path=False,
        rich_tracebacks=True,
        markup=True,
    )
    handler.setFormatter(logging.Formatter("%(message)s"))
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(numeric)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a named logger."""
    return logging.getLogger(name)
