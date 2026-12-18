#!/usr/bin/env python3
"""
Media File Title Fixer

Entry point of the application.
Sets a clean Title metadata on .mkv and .mp4 files based on filename.
"""

import sys
from pathlib import Path

from path_utils import get_path, validate_path, collect_media_files
from stats import initialize_stats
from display import ProgressDisplay
from title import generate_title
from process import process_file
from config import PADDING_SIZE
from summary import print_summary


def main() -> None:
    """Main function to process media files and print a summary."""
    media_path = get_path()
    validate_path(media_path)

    files: list[Path] = collect_media_files(media_path)
    if not files:
        print("No .mkv or .mp4 files found.")
        sys.exit(0)

    stats = initialize_stats(files)
    display = ProgressDisplay(len(files), PADDING_SIZE)

    try:
        for file in files:
            title = generate_title(file)

            if title:
                process_file(file, title, display, stats)
            else:
                stats.add_error(file.name, "Could not parse filename")
                display.render(
                    file,
                    status_line=f"✗ Skipped: {file.name}",
                    detail_line="Could not parse filename",
                )
    finally:
        display.finish()

    print_summary(stats, PADDING_SIZE)
    print(stats.mp4_total_size)


if __name__ == "__main__":
    main()
