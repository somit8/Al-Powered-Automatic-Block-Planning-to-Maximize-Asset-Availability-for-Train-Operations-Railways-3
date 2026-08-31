"""
Block Window Schemas
Models for block window endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from .base import BaseSchema


class BlockWindowBase(BaseSchema):
    """Base block window schema"""
    section_id: str = Field(..., description="Railway section ID")
    window_date: datetime = Field(..., description="Window date")
    start_time: datetime = Field(..., description="Start time")
    end_time: datetime = Field(..., description="End time")
    available_duration_minutes: int = Field(..., description="Available duration in minutes")
    window_type: str = Field("REGULAR_NIGHT", description="Window type")
    availability_status: str = Field("AVAILABLE", description="Availability status")
    primary_track: str = Field(..., description="Primary track")
    remarks: Optional[str] = Field(None, description="Remarks")


class BlockWindowCreate(BlockWindowBase):
    """Schema for creating a block window"""
    pass


class BlockWindowUpdate(BaseModel):
    """Schema for updating a block window"""
    availability_status: Optional[str] = None
    window_type: Optional[str] = None
    primary_track: Optional[str] = None
    remarks: Optional[str] = None


class BlockWindowResponse(BlockWindowBase):
    """Schema for block window response"""
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BlockWindowListResponse(BaseSchema):
    """Schema for list of block windows"""
    windows: list[BlockWindowResponse]
    total: int
    page: Optional[int] = 1
    page_size: Optional[int] = 50
