"""Logging utilities for Pac-Man game."""

import logging
import sys
from pathlib import Path
from typing import Optional

from src.config import LOG_LEVEL, LOG_FILE


def setup_logger(name: str = "pacman", log_file: Optional[str] = None) -> logging.Logger:
    """Setup a logger with console and file handlers.
    
    Args:
        name: Logger name
        log_file: Optional log file path. If None, uses config default.
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL.upper()))
    
    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, LOG_LEVEL.upper()))
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler
    log_file_path = Path(log_file or LOG_FILE)
    try:
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    except (IOError, PermissionError) as e:
        logger.warning(f"Could not create log file at {log_file_path}: {e}")
    
    return logger


# Module-level logger
logger = setup_logger("pacman")
