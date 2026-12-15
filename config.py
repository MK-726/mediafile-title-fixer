"""Contstatns and regex patterns for media file title generation."""


import re


EXTENSIONS = {".mkv", ".mp4"}

EPISODE_PATTERN = re.compile(
    r"^(?P<title>.+?)\.(?P<episode>S\d{2}E\d{2})\.(?P<resolution>\d{3,4}p)",
    re.IGNORECASE,
)

FILM_PATTERN = re.compile(
    r"^(?P<title>.+?)\.(?P<year>19\d{2}|20\d{2})\.(?P<resolution>\d{3,4}p)",
    re.IGNORECASE,
)

PADDING_SIZE = 2
