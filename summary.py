"""
Summary Module
This module provides a function to print a summary of the processing results,
including the number of files processed, updated, skipped, and any errors encountered.
"""

from stats import Stats
from config import PADDING_SIZE
from prompts import Mp4Action, Mp4ActionType


def print_summary(
        stats: Stats,
        mp4_decision: Mp4Action,
        processed_mkv: int,
        processed_mp4: int,
        padding_size: int = PADDING_SIZE) -> None:
    """Prints a summary of the processing results."""

    padding = " " * padding_size
    line = padding + "─" * 60

    # create the decision text
    if mp4_decision.action == Mp4ActionType.SKIP:
        decision_text = "Skip all"
    elif mp4_decision.action == Mp4ActionType.ALL:
        decision_text = "Process all"
    else:
        decision_text = f"Process {mp4_decision.limit} of {stats.mp4}"

    print(f"\n{line}")
    print(f"{padding}Summary")
    print(f"{line}\n")

    print((
        f"{padding}🔎 Files found      : {stats.mp4 + stats.mkv}  "
        f"(MKV: {stats.mkv} · MP4: {stats.mp4})"
    ))
    print(f"{padding}🎯 MP4 decision     : {decision_text}")
    print((
        f"{padding}⚙️  Files processed  : {stats.total}  "
        f"(MKV: {processed_mkv} · MP4: {processed_mp4})"
    ))
    print()

    print(f"{padding}Results")
    print(f"{padding}  ✓  Updated           : {stats.updated}")
    print(f"{padding}  •  Already correct   : {stats.already_correct}")
    print(f"{padding}  ✗  Failed            : {stats.failed}")
    print(f"{padding}  ▶▶ Skipped           : {stats.skipped}")
    print()

    print(f"{padding}⏱️  Completed in    : {stats.elapsed()}")

    if stats.errors:
        print()
        print(f"{padding}Errors ({len(stats.errors)}):")
        for err in stats.errors:
            print(f"{padding}  - {err}")

    print(line)
