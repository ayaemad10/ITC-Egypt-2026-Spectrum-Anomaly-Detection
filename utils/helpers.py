# utils/helpers.py
# General-purpose utility functions shared across the entire project.
# None of these functions are domain-specific — they handle common tasks
# (JSON I/O, filesystem ops, retry logic) so each module doesn't re-implement them.

import json
import os
import time
import functools
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from src.utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Timestamp
# ---------------------------------------------------------------------------

def format_timestamp(dt: datetime = None, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Return a formatted timestamp string.

    Args:
        dt:  datetime object to format. Defaults to now() if not provided.
        fmt: strftime format string.

    Returns:
        Formatted string, e.g. "2026-04-29 14:35:00".
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime(fmt)


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def load_json(path: str) -> Any:
    """
    Read a JSON file and return its contents.

    Args:
        path: Path to the JSON file.

    Returns:
        Parsed Python object (dict or list).

    Raises:
        FileNotFoundError: If the file does not exist.
        json.JSONDecodeError: If the file is not valid JSON.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    logger.debug(f"Loaded JSON from: {path}")
    return data


def save_json(data: Any, path: str, indent: int = 4) -> None:
    """
    Serialise a Python object to a JSON file.

    Args:
        data:   Object to serialise (must be JSON-serialisable).
        path:   Destination file path. Parent directories are created if missing.
        indent: Number of spaces for pretty-printing.
    """
    file_path = Path(path)
    ensure_dir(str(file_path.parent))
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)
    logger.debug(f"Saved JSON to: {path}")


# ---------------------------------------------------------------------------
# Filesystem
# ---------------------------------------------------------------------------

def ensure_dir(directory: str) -> str:
    """
    Create a directory (and any missing parents) if it does not already exist.

    Args:
        directory: Target directory path.

    Returns:
        The same path, for convenient chaining.
    """
    Path(directory).mkdir(parents=True, exist_ok=True)
    return directory


def get_file_size(path: str, unit: str = "KB") -> float:
    """
    Return the size of a file in the requested unit.

    Args:
        path: Path to the file.
        unit: One of "B", "KB", "MB", "GB". Defaults to "KB".

    Returns:
        File size as a float rounded to 4 decimal places.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    units = {"B": 1, "KB": 1024, "MB": 1024 ** 2, "GB": 1024 ** 3}
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    size_bytes = os.path.getsize(path)
    return round(size_bytes / units.get(unit.upper(), 1024), 4)


# ---------------------------------------------------------------------------
# Retry decorator
# ---------------------------------------------------------------------------

def retry_on_failure(
    max_attempts: int = 3,
    delay: float = 1.0,
    exceptions: tuple = (Exception,),
):
    """
    Decorator that retries a function on failure.

    Useful for network calls (Ollama, email alerts, SDR reads) that may
    fail transiently. Logs a warning on each failed attempt and raises the
    last exception once all attempts are exhausted.

    Args:
        max_attempts: Maximum number of attempts before giving up.
        delay:        Seconds to wait between attempts.
        exceptions:   Exception types that should trigger a retry.

    Example:
        @retry_on_failure(max_attempts=3, delay=2.0)
        def call_ollama():
            ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exc = e
                    logger.warning(
                        f"[{func.__name__}] Attempt {attempt}/{max_attempts} failed: {e}"
                    )
                    if attempt < max_attempts:
                        time.sleep(delay)
            logger.error(f"[{func.__name__}] All {max_attempts} attempts exhausted.")
            raise last_exc
        return wrapper
    return decorator
