#!/usr/bin/env python3
"""
Media File Title Fixer

Entry point of the application.
Sets a clean Title metadata on .mkv and .mp4 files based on filename.
"""

import sys
from pathlib import Path

from path_utils import get_path, validate_path, collect_media_files
from prompts import ask_mp4_action, Mp4ActionType, Mp4Action
from stats import Stats, initialize_stats
from display import ProgressDisplay
from title import generate_title
from process import process_file
from config import PADDING_SIZE
from summary import print_summary


def main() -> None:
    """Main function to process media files and print a summary."""
    media_path = get_path()
    validate_path(media_path)

    files = collect_media_files(media_path)
    if not files:
        _exit("No .mkv or .mp4 files found.")

    stats = initialize_stats(files)
    mp4_decision = ask_mp4_action(stats.mp4, stats.mp4_total_size)

    files_to_process, processed_mkv, processed_mp4 = _filter_files(
        files, mp4_decision, stats
    )
    if not files_to_process:
        _exit(f"{' ' * PADDING_SIZE}No files left to process.")

    stats.total = len(files_to_process)

    display = ProgressDisplay(total=stats.total, padding=PADDING_SIZE)

    stats.start_timer()

    _process_files(files_to_process, stats, display)

    print_summary(stats, mp4_decision, processed_mkv, processed_mp4, PADDING_SIZE)


def _process_files(
    files_to_process: list[Path], stats: Stats, display: ProgressDisplay
) -> None:
    """Process each file and update the progress display."""
    try:
        for file in files_to_process:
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


def _filter_files(
        files: list[Path], mp4_decision: Mp4Action, stats: Stats
) -> tuple[list[Path], int, int]:
    """Filter the file list according to the user's decision on MP4 files."""

    filtered = []
    processed_mkv = 0
    processed_mp4 = 0

    for file in files:
        if file.suffix.lower() == ".mp4":
            if mp4_decision.action == Mp4ActionType.SKIP:
                stats.skipped += 1
                continue
            if (
                mp4_decision.action == Mp4ActionType.FIRST_N and
                processed_mp4 >= mp4_decision.limit
            ):
                stats.skipped += 1
                continue
            processed_mp4 += 1
        else:
            processed_mkv += 1

        filtered.append(file)

    return filtered, processed_mkv, processed_mp4


def _exit(message: str) -> None:
    """Print a message and exit the program."""
    print(message)
    sys.exit(0)


if __name__ == "__main__":
    main()
