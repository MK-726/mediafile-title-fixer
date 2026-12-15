"""
MKV metadata Handling Module
This module provides functions to handle MKV files,
including getting and setting the container title,
cleaning track titles, and updating the title with proper error handling.
"""


import subprocess
import json
from pathlib import Path

from stats import Stats
from display import ProgressDisplay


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
