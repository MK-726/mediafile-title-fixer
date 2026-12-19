"""User prompts and interactive questions."""

from typing import NamedTuple
from enum import Enum

from utils import format_size
from config import PADDING_SIZE


PADDING = " " * PADDING_SIZE


class Mp4ActionType(Enum):
    """Possible actions the user can choose for MP4 files."""
    ALL = "all"
    FIRST_N = "first_n"
    SKIP = "skip"


class Mp4Action(NamedTuple):
    """Result of the MP4 action prompt."""
    action: Mp4ActionType
    limit: int = 0


def ask_mp4_action(mp4_count: int, mp4_total_size: int) -> Mp4Action:
    """
    Ask the user what to do with MP4 files.

    Returns:
        Mp4Action with the selected action and optional limit.
    """
    if mp4_count == 0:
        return Mp4Action(Mp4ActionType.SKIP)

    _render_mp4_detection_prompt(mp4_count, mp4_total_size)
    _render_mp4_processing_options_menu()

    while True:
        choice = input(f"{PADDING}Enter your choice [1/2/3]: ").strip()

        if choice == "1":
            return Mp4Action(Mp4ActionType.ALL)

        if choice == "3":
            return Mp4Action(Mp4ActionType.SKIP)

        if choice == "2":
            return _ask_mp4_limit(mp4_count)

        print(f"{PADDING}Invalid choice. Please enter 1, 2, or 3.")


def _ask_mp4_limit(mp4_count: int) -> Mp4Action:
    """Ask the user how many MP4 files to process."""
    while True:
        raw_number = input(
            f"{PADDING}How many MP4 files to process? (1-{mp4_count}): "
        ).strip()

        if not raw_number.isdigit():
            print(f"{PADDING}Please enter a valid number.")
            continue

        number = int(raw_number)
        if 1 <= number <= mp4_count:
            return Mp4Action(Mp4ActionType.FIRST_N, number)
        print(f"{PADDING}Please enter a number between 1 and {mp4_count}.")


def _render_mp4_detection_prompt(mp4_count: int, mp4_total_size: int) -> None:
    """Show MP4 count, total size, and a warning."""
    size_str = format_size(mp4_total_size)

    print(f"\n{PADDING}📦 MP4 files detected:")
    print(f"{PADDING}  • Count : {mp4_count}")
    print(f"{PADDING}  • Size  : {size_str}\n")
    print(
        f"{PADDING}⚠️  Processing MP4 files can take a long time (they are remuxed).\n"
    )


def _render_mp4_processing_options_menu() -> None:
    """Show the available MP4 processing options."""
    print(f"{PADDING}What would you like to do?\n")
    print(f"{PADDING}  1. ✅ Process all MP4 files")
    print(f"{PADDING}  2. 🔢 Process only the first N MP4 files")
    print(f"{PADDING}  3. ⏭️  Skip all MP4 files")
    print()
