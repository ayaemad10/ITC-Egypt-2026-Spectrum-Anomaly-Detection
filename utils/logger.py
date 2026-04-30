# utils/logger.py
# Unified logging setup for the entire project.
# Writes to both the console and a rotating log file under LOG_DIR.
# All modules obtain a logger via get_logger(__name__) — never call
# logging.basicConfig() or add handlers elsewhere.

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

from src.utils.config import LOG_DIR, DEBUG_MODE

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LOG_FILE     = os.path.join(LOG_DIR, "spectrum.log")
MAX_BYTES    = 5 * 1024 * 1024  # Rotate after 5 MB; keeps last 3 backups
BACKUP_COUNT = 3
LOG_LEVEL    = logging.DEBUG if DEBUG_MODE else logging.INFO
LOG_FORMAT   = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT  = "%Y-%m-%d %H:%M:%S"

# Registry to avoid duplicate handlers when get_logger is called multiple times
_loggers: dict = {}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _setup_root_logger() -> None:
    """Configure the root logger exactly once (idempotent)."""
    Path(LOG_DIR).mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    if root.handlers:
        return  # Already configured — skip to avoid duplicate output

    root.setLevel(LOG_LEVEL)
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # Console handler — useful during development and debugging
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOG_LEVEL)
    console_handler.setFormatter(formatter)

    # Rotating file handler — persists logs across restarts
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(LOG_LEVEL)
    file_handler.setFormatter(formatter)

    root.addHandler(console_handler)
    root.addHandler(file_handler)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger, initialising the root logger on first call.

    Usage:
        from src.utils.logger import get_logger
        logger = get_logger(__name__)
        logger.info("Model loaded successfully")
        logger.error("Database connection failed")

    Args:
        name: Module name — always pass __name__ for clear log attribution.

    Returns:
        A configured logging.Logger instance.
    """
    if name not in _loggers:
        _setup_root_logger()
        _loggers[name] = logging.getLogger(name)
    return _loggers[name]
