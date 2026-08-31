"""
Health Router
API endpoints for health checks and system status
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..core import get_db, logger
from ..schemas import HealthResponse
from ..database.session import test_db_connection

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Returns basic health-check status for COMPASS backend service.

    Returns:
        HealthResponse: Service health status and metadata
    """
    logger.info("Health check requested")

    db_conn = test_db_connection()

    return HealthResponse(
        status="healthy",
        service="compass-backend",
        version="1.0.0",
        database=db_conn["status"],
        optimizer="Google OR-Tools CP-SAT Ready",
        active_corridor="GZB-ALJN HDN-1 (Synthetic)"
    )
