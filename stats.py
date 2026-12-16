"""Stats module for collecting processing statistics and errors."""

from dataclasses import dataclass, field
from time import time

from utils import format_duration


@dataclass
class Stats:
    """Collects statistics and errors during processing."""

    total: int = 0
    mkv: int = 0
    mp4: int = 0

    updated: int = 0
    already_correct: int = 0
    skipped: int = 0
    failed: int = 0

    errors: list[str] = field(default_factory=list)
    start_time: float = field(default_factory=time)

    def add_error(self, filename: str, message: str) -> None:
        """Record an error for a file and increment the failed counter."""
        self.errors.append(f"{filename} → {message}")
        self.failed += 1

    def elapsed(self) -> str:
        """
        Return the elapsed time in a human-friendly format.
        """

        return format_duration(time() - self.start_time, show_ms=True)
