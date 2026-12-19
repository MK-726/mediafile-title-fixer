"""
Utility functions for media title fixer.
"""


def format_duration(seconds: float, show_ms: bool = False) -> str:
    """
    Format a duration given in seconds into a compact human-readable string.

    Examples:
        12        → "12s"
        187       → "3m 07s"
        3722      → "1h 02m 02s"
        1.234     → "1s 234ms"   (when show_ms=True)
    """
    if show_ms:
        total_ms = int(seconds * 1000)
        hour, remainder = divmod(total_ms, 3_600_000)
        minute, remainder = divmod(remainder, 60_000)
        second, ms = divmod(remainder, 1_000)
    else:
        total_seconds = int(seconds)
        hour, remainder = divmod(total_seconds, 3_600)
        minute, second = divmod(remainder, 60)
        ms = 0

    parts: list[str] = []
    if hour:
        parts.append(f"{hour}h")
    if minute or hour:
        parts.append(f"{minute}m")
    if second or not parts:
        parts.append(f"{second:02d}s")
    if show_ms and (ms or not parts):
        parts.append(f"{ms}ms")

    return " ".join(parts)


def format_size(size: int) -> str:
    """
    Format a size in bytes into a human-readable string with appropriate units.
    """
    size_f = float(size)

    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size_f) < 1024.0:
            return f"{size_f:.1f} {unit}"
        size_f /= 1024.0

    return f"{size_f:.1f} PB"  # fallback for extremely large sizes
