"""
COMPASS Database Session & Connection Manager
Supports Supabase PostgreSQL connection with fallback to local SQLite for isolated testing.
"""

import os
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

# Fetch database URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./compass_local.db"
)

# Handle special PostgreSQL url formats if provided (e.g. postgres:// vs postgresql://)
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Configure engine
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator:
    """Dependency for obtaining database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_db_connection() -> dict:
    """Tests connection to the configured database."""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1")).scalar()
            return {
                "status": "connected",
                "database_engine": engine.dialect.name,
                "ping_result": result
            }
    except Exception as e:
        return {
            "status": "error",
            "error_details": str(e),
            "database_engine": engine.dialect.name
        }
