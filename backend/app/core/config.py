"""
COMPASS Core Configuration
Environment variables and application settings
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings with environment variable support"""

    # Application
    APP_NAME: str = "COMPASS Engine API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "sqlite:///./compass_local.db"
    DB_ECHO: bool = False

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:3001", "*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]

    # API
    API_V1_PREFIX: str = "/api"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Optimization
    MAX_SOLVER_TIME_SECONDS: int = 300

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
