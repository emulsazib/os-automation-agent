"""Logging utilities for the application."""

from __future__ import annotations

import logging
from logging import Logger
from pathlib import Path

from config.settings import LOG_LEVEL


def get_logger(name: str, log_file: str | None = None) -> Logger:
    """Create or return a configured logger.

    Args:
        name: Logger name.
        log_file: Optional log file path.

    Returns:
        Configured Logger instance.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(LOG_LEVEL)

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
