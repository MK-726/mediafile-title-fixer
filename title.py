"""Title generation based on filename."""

from pathlib import Path

from config import EPISODE_PATTERN, FILM_PATTERN, SEASON_EPISODE_PATTERN


def generate_title(file: Path) -> str | None:
    """
    Generate a clean title based on the filename and return it,
    or None if it cannot be generated.
    """
    name = file.stem

    match = EPISODE_PATTERN.search(name)
    if match:
        title = match.group("title").replace(".", " ").strip()
        episode_raw = match.group("episodes").upper()
        resolution = match.group("resolution")

        # multi-episode filename/file
        bits = SEASON_EPISODE_PATTERN.findall(episode_raw)
        season, episodes = bits[0], bits[1:]
        episode = f"{season}{'&'.join(episodes)}"

        return f"{title} ({episode}) - {resolution}"

    match = FILM_PATTERN.search(name)
    if match:
        title = match.group("title").replace(".", " ").strip()
        year = match.group("year")
        resolution = match.group("resolution")
        return f"{title} ({year}) - {resolution}"

    return None
