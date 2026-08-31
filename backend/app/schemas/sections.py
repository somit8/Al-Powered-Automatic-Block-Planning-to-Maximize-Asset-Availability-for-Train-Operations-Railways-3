"""
Railway Section Schemas
Models for railway section endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from .base import BaseSchema


class RailwaySectionBase(BaseSchema):
    """Base railway section schema"""
    section_code: str = Field(..., description="Unique section code")
    name: str = Field(..., description="Section name")
    from_station_code: str = Field(..., description="From station code")
    to_station_code: str = Field(..., description="To station code")
    track_type: str = Field(..., description="Track type (UP_MAIN, DOWN_MAIN, etc.)")
    start_km: float = Field(..., description="Start kilometer")
    end_km: float = Field(..., description="End kilometer")
    length_km: float = Field(..., description="Length in kilometers")
    max_speed_kmph: Optional[int] = Field(130, description="Maximum speed")
    default_headway_min: Optional[int] = Field(6, description="Default headway")
    ohe_elementary_section: Optional[str] = Field(None, description="OHE section")
    is_electrified: Optional[bool] = Field(True, description="Electrified flag")
    has_automatic_signaling: Optional[bool] = Field(True, description="Auto signaling flag")
    division: Optional[str] = Field("PRAYAGRAJ", description="Railway division")
    zone: Optional[str] = Field("NCR", description="Railway zone")
    coordinates: Optional[Dict[str, Any]] = Field(None, description="Geographic coordinates")


class RailwaySectionCreate(RailwaySectionBase):
    """Schema for creating a railway section"""
    pass


class RailwaySectionUpdate(BaseModel):
    """Schema for updating a railway section"""
    name: Optional[str] = None
    from_station_code: Optional[str] = None
    to_station_code: Optional[str] = None
    track_type: Optional[str] = None
    start_km: Optional[float] = None
    end_km: Optional[float] = None
    length_km: Optional[float] = None
    max_speed_kmph: Optional[int] = None
    default_headway_min: Optional[int] = None
    ohe_elementary_section: Optional[str] = None
    is_electrified: Optional[bool] = None
    has_automatic_signaling: Optional[bool] = None
    division: Optional[str] = None
    zone: Optional[str] = None
    coordinates: Optional[Dict[str, Any]] = None


class RailwaySectionResponse(RailwaySectionBase):
    """Schema for railway section response"""
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RailwaySectionListResponse(BaseSchema):
    """Schema for list of railway sections"""
    sections: list[RailwaySectionResponse]
    total: int
    page: Optional[int] = 1
    page_size: Optional[int] = 50
