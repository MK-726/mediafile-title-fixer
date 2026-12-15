"""
Summary Module
This module provides a function to print a summary of the processing results,
including the number of files processed, updated, skipped, and any errors encountered.
"""

from stats import Stats


def print_summary(stats: Stats, padding_size: int = 4) -> None:
    """Prints a summary of the processing results."""

    spacer_length = 60
    padding = " " * padding_size
    print(padding + "─" * spacer_length)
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
