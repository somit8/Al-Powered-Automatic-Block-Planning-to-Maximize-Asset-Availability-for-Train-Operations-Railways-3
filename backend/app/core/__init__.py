"""
COMPASS Core Module
Configuration, logging, exceptions, and utilities
"""

from .config import settings
from .logging import logger
from .exceptions import (
    CompassException,
    DatabaseException,
    ResourceNotFoundException,
    ValidationException,
    OptimizationException,
    not_found_exception,
    validation_exception
)
from .database import get_db

__all__ = [
    "settings",
    "logger",
    "CompassException",
    "DatabaseException",
    "ResourceNotFoundException",
    "ValidationException",
    "OptimizationException",
    "not_found_exception",
    "validation_exception",
    "get_db"
]
