"""Title generation based on filename."""

from pathlib import Path

from config import EPISODE_PATTERN, FILM_PATTERN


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
