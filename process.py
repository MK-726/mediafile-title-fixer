"""
Process Module for Media File Title Fixer
This module provides the process_file function to handle the processing of media files,
including setting the title metadata for .mkv and .mp4 files based on the generated 
title from the filename. It also manages the display of progress and updates statistics. 
"""

from pathlib import Path

from stats import Stats
from display import ProgressDisplay
from mkv import set_mkv_title
from mp4 import get_current_mp4_title, set_mp4_title


def process_file(
        file: Path, title: str, display: ProgressDisplay, stats: Stats
) -> None:
    """
    Process a media file by setting its title metadata based on the generated title.
    """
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
