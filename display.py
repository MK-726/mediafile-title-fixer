"""Module for displaying live processing progress in the terminal."""

from __future__ import annotations

import sys
import threading
from pathlib import Path
from time import monotonic

from utils import format_duration


class ProgressDisplay:
    """
    Display live processing progress in the terminal.

    Features:
    - Path is always shown
    - Only one file status is visible at a time
    - Progress line (count / percent / ETC) updates every second
      even while a long file is being processed
    - Cursor is hidden during processing
    """

    def __init__(self, total: int, padding: int = 1) -> None:
        if total <= 0:
            raise ValueError("total must be greater than zero")
        if padding < 0:
            raise ValueError("padding cannot be negative")

        self.total = total
        self.padding = padding

        self.current = 0
        self.start_time = monotonic()

        self.rendered_lines = 0
        self.started = False
        self.last_path: Path | None = None

        # Threading
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        # Current state drawn by the background thread
        self._current_file: Path | None = None
        self._status_line: str = ""
        self._detail_line: str | None = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _clear_display(self) -> None:
        """Clear the previously rendered display."""
        if self.rendered_lines == 0:
            return

        sys.stdout.write(f"\033[{self.rendered_lines}A")
        sys.stdout.write("\r\033[J")
        sys.stdout.flush()
        self.rendered_lines = 0

    def _build_display(self) -> list[str]:
        """Build the lines that make up the current progress display."""
        if self._current_file is None:
            return []

        prefix = " " * self.padding
        file = self._current_file

        # Calculate ETC
        elapsed = monotonic() - self.start_time
        average = elapsed / self.current if self.current else 0
        remaining = average * (self.total - self.current)
        etc = format_duration(remaining)

        percent = (self.current / self.total) * 100

        lines: list[str] = []

        # Path (always shown)
        lines.append(f"{prefix}Path: {file.parent}")
        lines.append("")

        # Status
        for line in (self._status_line.splitlines() or [""]):
            lines.append(f"{prefix}{line}")

        # Detail
        if self._detail_line:
            for line in (self._detail_line.splitlines() or [""]):
                if not line.lstrip().startswith("→"):
                    lines.append(f"{prefix}    → {line}")
                else:
                    lines.append(f"{prefix}{line}")
        else:
            lines.append("")

        # Progress line
        lines.append("")
        lines.append(
            f"{prefix}[ {self.current}/{self.total} ] | {percent:.1f}% | ETC: {etc}"
        )

        return lines

    def _redraw(self, full: bool = True) -> None:
        """
        Redraw the display.

        full=True  → redraw everything (used when file changes)
        full=False → only update the progress line (used by background thread)
        """
        with self._lock:
            lines = self._build_display()
            if not lines:
                return

            if full or self.rendered_lines == 0:
                self._clear_display()
                sys.stdout.write("\n".join(lines) + "\n")
                self.rendered_lines = len(lines)
            else:
                # Only update the last line (progress line)
                # Move cursor up to the progress line
                sys.stdout.write(f"\033[{1}A")      # move up 1 line
                sys.stdout.write("\r\033[2K")       # clear the line
                sys.stdout.write(lines[-1] + "\n")  # write new progress line

            sys.stdout.flush()

    def _updater(self) -> None:
        """Background thread that refreshes the ETC every second."""
        while not self._stop_event.wait(1.0):
            self._redraw(full=False)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def render(
        self,
        file: Path,
        status_line: str,
        detail_line: str | None = None,
    ) -> None:
        """
        Update the display with a new file status.
        Also forces an immediate redraw.
        """
        if self.current >= self.total:
            raise RuntimeError("All files have already been processed")

        with self._lock:
            self.current += 1
            self._current_file = file
            self._status_line = status_line
            self._detail_line = detail_line

            if not self.started:
                # Leave a blank line after the shell prompt and hide cursor
                sys.stdout.write("\n")
                sys.stdout.write("\033[?25l")  # hide cursor
                sys.stdout.flush()
                self.started = True

                # Start background updater
                self._stop_event.clear()
                self._thread = threading.Thread(
                    target=self._updater,
                    daemon=True,
                    name="ProgressDisplayUpdater",
                )
                self._thread.start()

        # Immediate redraw so the user sees the new file right away
        self._redraw()

    def finish(self) -> None:
        """Stop the updater, clear the display and restore the cursor."""
        self._stop_event.set()

        if self._thread is not None:
            self._thread.join(timeout=1.5)
            self._thread = None

        self._clear_display()

        if self.started:
            sys.stdout.write("\033[?25h")  # show cursor again
            sys.stdout.flush()
            self.started = False
