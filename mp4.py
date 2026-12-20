"""
MP4 Metadata Handling Module
This module provides functions to get
and set the title metadata of MP4 files
using ffmpeg and ffprobe.
"""


import subprocess
from pathlib import Path

from display import ProgressDisplay
from stats import Stats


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
    """
    Set the title metadata on an MP4 file using ffmpeg (stream copy).
    Shows a live "Updating..." status while working.
    """
    temp_file = file.with_suffix(".tmp.mp4")

    display.render(
        file,
        status_line=f"… Updating: {file.name}",
        detail_line=f'"{title}"',
    )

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
