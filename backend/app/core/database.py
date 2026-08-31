"""
COMPASS Database Dependency
Provides database session for dependency injection
"""

from typing import Generator
from sqlalchemy.orm import Session
from ..database.session import SessionLocal
from .logging import logger


def get_db() -> Generator[Session, None, None]:
    """
    Dependency that provides a database session.
    Automatically closes the session after the request.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()
