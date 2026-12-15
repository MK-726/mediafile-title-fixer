"""Module for displaying live processing progress in the terminal."""


import sys
from pathlib import Path
from time import monotonic


class ProgressDisplay:
    """
    Display live processing progress in the terminal.
    """

    def __init__(self, total: int, padding: int = 4) -> None:
        """Initialize the progress display."""
        if total <= 0:
            raise ValueError("total must be greater than zero")

        if padding < 0:
            raise ValueError("padding cannot be negative")

        self.total = total
        self.padding = padding

        self.current: int = 0
        self.start_time: float = monotonic()

        self.rendered_lines: int = 0
        self.started: bool = False
        self.last_path: Path | None = None

    def _clear_display(self) -> None:
        """Clear the previously rendered display."""
        if self.rendered_lines == 0:
            return

        # Move to the empty line above the display.
        sys.stdout.write(f"\033[{self.rendered_lines}A")
        sys.stdout.write("\r\033[J")
        sys.stdout.flush()

        self.rendered_lines = 0

    def _build_display(
        self,
        file: Path,
        status_line: str,
        detail_line: str | None,
    ) -> list[str]:
        """Build the lines that make up the progress display."""
        prefix = " " * self.padding

        elapsed = monotonic() - self.start_time
        average = elapsed / self.current
        remaining = average * (self.total - self.current)

        mins, secs = divmod(int(remaining), 60)
        percent = (self.current / self.total) * 100
        etc = f"{mins}m {secs:02d}s"

        lines: list[str] = []

        # Path
        current_path = file.parent
        if self.last_path != current_path:
            self.last_path = current_path
        lines.append(f"{prefix}Path: {current_path}")
        lines.append("")

        # Status line(s)
        for line in (status_line.splitlines() or [""]):
            lines.append(f"{prefix}{line}")

        # Detail line(s)
        if detail_line:
            for line in (detail_line.splitlines() or [""]):
                if not line.startswith("→") and not line.startswith("    →"):
                    lines.append(f"{prefix}    → {line}")
                else:
                    lines.append(f"{prefix}{line}")
        else:
            lines.append("")

        lines.append("")
        lines.append(
            f"{prefix}[ {self.current}/{self.total} ] | {percent:.1f}% | ETC: {etc}"
        )

        return lines

    def render(
        self,
        file: Path,
        status_line: str,
        detail_line: str | None = None,
    ) -> None:
        """Render the current processing progress."""
        if self.current >= self.total:
            raise RuntimeError("All files have already been processed")

        self.current += 1

        if self.rendered_lines:
            self._clear_display()
        else:
            # Leave an empty line between the shell prompt and Path.
            sys.stdout.write("\n")

        if not self.started:
            sys.stdout.write("\033[?25l")
            self.started = True

        lines = self._build_display(
            file=file,
            status_line=status_line,
            detail_line=detail_line,
        )

        sys.stdout.write("\n".join(lines) + "\n")
        sys.stdout.flush()

        self.rendered_lines = len(lines)

    def finish(self) -> None:
        """Clear the progress display and restore the terminal cursor."""
        self._clear_display()

        if self.started:
            sys.stdout.write("\033[?25h")
            sys.stdout.flush()
            self.started = False
