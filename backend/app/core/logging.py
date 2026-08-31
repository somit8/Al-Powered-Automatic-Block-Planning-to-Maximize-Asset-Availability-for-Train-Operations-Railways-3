"""
COMPASS Logging Configuration
Centralized logging setup for the application
"""

import logging
import sys
from .config import settings


def setup_logging():
    """Configure application logging"""

    # Create logger
    logger = logging.getLogger("compass")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Create formatter
    formatter = logging.Formatter(settings.LOG_FORMAT)
    handler.setFormatter(formatter)

    # Add handler to logger
    logger.addHandler(handler)

    return logger


# Global logger instance
logger = setup_logging()
