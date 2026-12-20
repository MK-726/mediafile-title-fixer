"""Stats module for collecting processing statistics and errors."""

from dataclasses import dataclass, field
from time import time
from pathlib import Path

from utils import format_duration


@dataclass
class Stats:
    """Collects statistics and errors during processing."""

    total: int = 0
    mkv: int = 0
    mp4: int = 0
    mp4_total_size: int = 0

    updated: int = 0
    already_correct: int = 0
    skipped: int = 0
    failed: int = 0

    errors: list[str] = field(default_factory=list)
    start_time: float | None = None

    def add_error(self, filename: str, message: str) -> None:
        """Record an error for a file and increment the failed counter."""
        self.errors.append(f"{filename} → {message}")
        self.failed += 1

    def start_timer(self) -> None:
        """Start (or restart) the timer. Call this right before processing begins."""
        self.start_time = time()

    def elapsed(self) -> str:
        """
        Return the elapsed time in a human-friendly format.
        Returns "0ms" if the timer was never started.
        """
        if self.start_time is None:
            return "0ms"

        return format_duration(time() - self.start_time, show_ms=True)


def initialize_stats(files: list[Path]) -> Stats:
    """
    Create a Stats object and populate it with initial counts
    based on the provided files.
    """
    try:
        stats = Stats(total=len(files))

        for file in files:
            suffix = file.suffix.lower()

            if suffix == ".mkv":
                stats.mkv += 1
            elif suffix == ".mp4":
                stats.mp4 += 1
                stats.mp4_total_size += file.stat().st_size

        return stats
    except OSError as exc:
        message = f"Failed to access file stats: {exc}"
        raise RuntimeError(message) from exc
