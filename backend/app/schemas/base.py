"""
Base Schemas
Common schema definitions used throughout the application
"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BaseSchema(BaseModel):
    """Base schema with common fields"""

    class Config:
        from_attributes = True  # Allow ORM model conversion


class IDSchema(BaseSchema):
    """Schema for object IDs"""
    id: str


class TimestampSchema(BaseSchema):
    """Schema with timestamp fields"""
    created_at: datetime
    updated_at: Optional[datetime] = None
