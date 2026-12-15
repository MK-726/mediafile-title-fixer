"""
Path Utilities for Media File Title Fixer
This module provides utility functions getting path from command line arguments, 
validating the path, and collecting media files with specified extensions.
"""


import os
import sys
from pathlib import Path

from config import EXTENSIONS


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
    if not _has_media_files(path):
        print(f"Error: No .mkv or .mp4 files found in '{path}'.")
        sys.exit(1)


def _has_media_files(path: Path) -> bool:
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
