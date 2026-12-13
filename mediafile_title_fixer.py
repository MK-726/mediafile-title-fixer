#!/usr/bin/env python3
"""
Media File Title Fixer
Sets a clean Title metadata on .mkv and .mp4 files based on filename.
"""

import sys
import os
import re
import subprocess
import json
from pathlib import Path
from time import time
from dataclasses import dataclass, field


EXTENSIONS = {".mkv", ".mp4"}

EPISODE_PATTERN = re.compile(
    r"^(?P<title>.+?)\.(?P<episode>S\d{2}E\d{2})\.(?P<resolution>\d{3,4}p)",
    re.IGNORECASE,
)

FILM_PATTERN = re.compile(
    r"^(?P<title>.+?)\.(?P<year>19\d{2}|20\d{2})\.(?P<resolution>\d{3,4}p)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Stats
# ---------------------------------------------------------------------------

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
        total_ms = int((time() - self.start_time) * 1000)

        hour, remainder = divmod(total_ms, 3_600_000)
        minute, remainder = divmod(remainder, 60_000)
        second, ms = divmod(remainder, 1_000)

        parts = []

        if hour > 0:
            parts.append(f"{hour}h")
        if minute > 0:
            parts.append(f"{minute}m")
        if second > 0:
            parts.append(f"{second:02d}s")
        if ms or not parts:
            parts.append(f"{ms}ms")

        return " ".join(parts)


# ---------------------------------------------------------------------------
# Progress Display
# ---------------------------------------------------------------------------

class ProgressDisplay:
    """
    Handles the live display of processing progress of media files in the terminal.
    """

    def __init__(self, total: int):
        """Initialize the progress display with the total number of files."""
        self.total = total
        self.current = 0
        self.start_time = time()
        self.last_path: Path | None = None
        self.lines_printed = 0

    def _move_up_and_clear(self, lines: int) -> None:
        """Clear the terminal view for the specified number of lines."""
        for _ in range(lines):
            sys.stdout.write("\033[1A")
            sys.stdout.write("\033[2K")
        sys.stdout.flush()

    def render(
            self, file: Path, status_line: str, detail_line: str | None = None
    ) -> None:
        """Render the current live progress of the file processing."""
        self.current += 1
        current_path = file.parent

        # Handle Path
        if current_path != self.last_path:
            if self.last_path is not None:
                self._move_up_and_clear(self.lines_printed + 2)

            print()
            print(f"Path: {current_path}")
            print()
            self.last_path = current_path
            self.lines_printed = 0
        else:
            self._move_up_and_clear(self.lines_printed)

        # File status
        print(status_line)
        lines = 1

        if detail_line:
            print(f"    → {detail_line}")
            lines += 1
        else:
            print()
            lines += 1

        print()
        lines += 1

        # Progress line
        percent = (self.current / self.total) * 100
        elapsed = time() - self.start_time
        remaining = (elapsed / self.current) * \
            (self.total - self.current) if self.current else 0
        mins, secs = divmod(int(remaining), 60)
        etc = f"{mins}m {secs:02d}s"

        print(f"[ {self.current}/{self.total} ] | {percent:.1f}% | ETC: {etc}")
        lines += 1

        self.lines_printed = lines
        sys.stdout.flush()

    def finish(self) -> None:
        """Finalize the display after processing is complete."""
        if self.lines_printed > 0:
            self._move_up_and_clear(self.lines_printed + 2)


# ---------------------------------------------------------------------------
# Path & Validation
# ---------------------------------------------------------------------------

def get_path() -> Path:
    """
    Get the path to the media files from command line arguments
    and return it as a Path object.
    """
    if len(sys.argv) < 2:
        print("Usage: python3 mediafile_title_fixer.py <path_to_media_library>")
        sys.exit(1)
    return Path(sys.argv[1]).expanduser().resolve()


def validate_path(path: Path) -> None:
    """Validated the path, provide error messages and exit if invalid."""
    if not path.exists():
        print(f"Error: Path '{path}' does not exist.")
        sys.exit(1)
    if not path.is_dir():
        print(f"Error: Path '{path}' is not a directory.")
        sys.exit(1)
    if not os.access(path, os.R_OK | os.W_OK):
        print(f"Error: No read/write permission for '{path}'.")
        sys.exit(1)
    if not has_media_files(path):
        print(f"Error: No .mkv or .mp4 files found in '{path}'.")
        sys.exit(1)


def has_media_files(path: Path) -> bool:
    """
    Check if the path contains any media files with the specified extensions.
    """
    return any(f.suffix.lower() in EXTENSIONS for f in path.rglob("*"))


def collect_media_files(path: Path) -> list[Path]:
    """Collect all media files with the specified extensions in the given path."""
    files = [
        f for f in path.rglob("*")
        if f.is_file() and f.suffix.lower() in EXTENSIONS
    ]
    return sorted(files)


# ---------------------------------------------------------------------------
# Title Generation
# ---------------------------------------------------------------------------

def generate_title(file: Path) -> str | None:
    """
    Generate a clean title based on the filename and return it,
    or None if it cannot be generated.
    """
    name = file.stem

    match = EPISODE_PATTERN.search(name)
    if match:
        title = match.group("title").replace(".", " ").strip()
        episode = match.group("episode").upper()
        resolution = match.group("resolution")
        return f"{title} ({episode}) - {resolution}"

    match = FILM_PATTERN.search(name)
    if match:
        title = match.group("title").replace(".", " ").strip()
        year = match.group("year")
        resolution = match.group("resolution")
        return f"{title} ({year}) - {resolution}"

    return None


# ---------------------------------------------------------------------------
# MKV Handling
# ---------------------------------------------------------------------------

def get_current_mkv_title(file: Path) -> str | None:
    try:
        result = subprocess.run(
            ["mkvmerge", "-J", str(file)],
            check=True,
            capture_output=True,
            text=True,
        )
        data = json.loads(result.stdout)
        return data.get("container", {}).get("properties", {}).get("title")
    except (subprocess.CalledProcessError, json.JSONDecodeError, KeyError):
        return None


def set_mkv_container_title(file: Path, title: str) -> None:
    subprocess.run(
        ["mkvpropedit", str(file), "--edit", "info", "--set", f"title={title}"],
        check=True,
        capture_output=True,
        text=True,
    )


def clean_track_titles(file: Path) -> None:
    tracks = ["track:v1", "track:a1", "track:a2", "track:s1", "track:s2"]
    for track in tracks:
        subprocess.run(
            ["mkvpropedit", str(file), "--edit", track, "--delete", "name"],
            check=False,
            capture_output=True,
            text=True,
        )


def set_mkv_title(
    file: Path, title: str, display: ProgressDisplay, stats: Stats
) -> None:
    try:
        current_title = get_current_mkv_title(file)

        if current_title == title:
            clean_track_titles(file)
            stats.already_correct += 1
            display.render(
                file,
                status_line=f"• Already correct: {file.name}",
                detail_line=f'"{title}"'
            )
        else:
            set_mkv_container_title(file, title)
            clean_track_titles(file)
            stats.updated += 1
            display.render(
                file,
                status_line=f"✓ Updated: {file.name}",
                detail_line=f'"{title}"'
            )

    except subprocess.CalledProcessError as e:
        error_msg = (e.stderr or e.stdout or "").strip()
        if "is not a Matroska file" in error_msg:
            stats.add_error(file.name, "not a valid Matroska file")
            display.render(
                file,
                status_line=f"✗ Skipped: {file.name}",
                detail_line="not a valid Matroska file"
            )
        else:
            stats.add_error(file.name, error_msg or "Unknown error")
            display.render(
                file,
                status_line=f"✗ Failed: {file.name}",
                detail_line=error_msg or "Unknown error"
            )


# ---------------------------------------------------------------------------
# MP4 Handling
# ---------------------------------------------------------------------------

def get_current_mp4_title(file: Path) -> str | None:
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format_tags=title",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(file),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        title = result.stdout.strip()
        return title if title else None
    except subprocess.CalledProcessError:
        return None


def set_mp4_title(
        file: Path, title: str, display: ProgressDisplay, stats: Stats
) -> None:
    temp_file = file.with_suffix(".tmp.mp4")

    try:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(file),
                "-metadata", f"title={title}",
                "-c", "copy",
                str(temp_file),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        temp_file.replace(file)
        stats.updated += 1
        display.render(
            file,
            status_line=f"✓ Updated: {file.name}",
            detail_line=f'"{title}"'
        )

    except subprocess.CalledProcessError as e:
        error_msg = (e.stderr or e.stdout or "").strip()
        stats.add_error(file.name, error_msg or "Unknown error")
        display.render(
            file,
            status_line=f"✗ Failed: {file.name}",
            detail_line=error_msg or "Unknown error"
        )
        if temp_file.exists():
            temp_file.unlink()


# ---------------------------------------------------------------------------
# Main Processing
# ---------------------------------------------------------------------------

def process_file(
        file: Path, title: str, display: ProgressDisplay, stats: Stats
) -> None:
    suffix = file.suffix.lower()

    if suffix == ".mkv":
        stats.mkv += 1
        set_mkv_title(file, title, display, stats)
    elif suffix == ".mp4":
        stats.mp4 += 1
        current_title = get_current_mp4_title(file)
        if current_title == title:
            stats.already_correct += 1
            display.render(
                file,
                status_line=f"• Already correct: {file.name}",
                detail_line=f'"{title}"'
            )
        else:
            set_mp4_title(file, title, display, stats)
    else:
        stats.skipped += 1
        display.render(
            file,
            status_line=f"✗ Skipped: {file.name}",
            detail_line="unsupported file type"
        )


def print_summary(stats: Stats) -> None:
    spacer_length = 60
    padding = " "
    print("\n" + padding + "─" * spacer_length)
    print(padding + "Summary")
    print(padding + "─" * spacer_length)
    print(f"{padding}Files processed : {stats.total}")
    print(f"{padding}  • MKV         : {stats.mkv}")
    print(f"{padding}  • MP4         : {stats.mp4}")
    print()
    print(padding + "Results")
    print(f"{padding}  ✓ Updated         : {stats.updated}")
    print(f"{padding}  • Already correct : {stats.already_correct}")
    print(f"{padding}  ✗ Skipped/Failed  : {stats.failed + stats.skipped}")
    print()
    print(f"{padding}Completed in    : {stats.elapsed()}")

    if stats.errors:
        print()
        print(f"{padding}Errors ({len(stats.errors)}):")
        for err in stats.errors:
            print(f"{padding}  - {err}")

    print(padding + "─" * spacer_length)


def main() -> None:
    media_path = get_path()
    validate_path(media_path)

    files = collect_media_files(media_path)
    if not files:
        print("No media files found.")
        sys.exit(0)

    stats = Stats(total=len(files))
    display = ProgressDisplay(total=len(files))

    for file in files:
        title = generate_title(file)
        if title:
            process_file(file, title, display, stats)
        else:
            stats.add_error(file.name, "Could not parse filename")
            display.render(
                file,
                status_line=f"✗ Skipped: {file.name}",
                detail_line="Could not parse filename"
            )

    display.finish()
    print_summary(stats)


if __name__ == "__main__":
    main()
