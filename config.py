"""Contstatns and regex patterns for media file title generation."""


import re


EXTENSIONS = {".mkv", ".mp4"}

EPISODE_PATTERN = re.compile(
    r"^(?P<title>.+?)\.(?P<episodes>S\d{2}E\d{2}(?:E\d{2})*)\.(?P<resolution>\d{3,4}p)",
    re.IGNORECASE,
)
SEASON_EPISODE_PATTERN = re.compile(r"S\d{2}|E\d{2}")


FILM_PATTERN = re.compile(
    r"^(?P<title>.+?)\.(?P<year>19\d{2}|20\d{2})\.(?P<resolution>\d{3,4}p)",
    re.IGNORECASE,
)

PADDING_SIZE = 2
