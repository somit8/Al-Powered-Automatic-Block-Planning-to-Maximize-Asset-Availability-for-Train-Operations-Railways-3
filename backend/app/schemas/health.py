"""
Health Schemas
API health check response models
"""

from pydantic import BaseModel
from .base import BaseSchema


class HealthResponse(BaseSchema):
    """Health check response"""
    status: str
    service: str
    version: str
    database: str
    optimizer: str
    active_corridor: str


class DatabaseStatusResponse(BaseSchema):
    """Detailed database status response"""
    connection: dict
    table_record_counts: dict
    status: str
