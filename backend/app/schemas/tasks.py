"""
Maintenance Task Schemas
Models for maintenance task endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from .base import BaseSchema


class MaintenanceTaskBase(BaseSchema):
    """Base maintenance task schema"""
    task_code: str = Field(..., description="Unique task code")
    department: str = Field(..., description="Department (ENGINEERING, S_AND_T, TRACTION)")
    section_id: str = Field(..., description="Railway section ID")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")

    asset_id: str = Field(..., description="Asset ID")
    asset_type: str = Field(..., description="Asset type")
    start_km: float = Field(..., description="Start kilometer")
    end_km: float = Field(..., description="End kilometer")
    track_type: str = Field(..., description="Track type")

    duration_minutes: int = Field(..., description="Duration in minutes")
    min_duration_minutes: int = Field(..., description="Minimum duration in minutes")
    earliest_start_time: Optional[datetime] = Field(None, description="Earliest start time")
    latest_finish_time: Optional[datetime] = Field(None, description="Latest finish time")

    criticality: Optional[str] = Field("HIGH", description="Criticality level")
    safety_risk: Optional[str] = Field("MODERATE", description="Safety risk")
    overdue_days: Optional[int] = Field(0, description="Overdue days")
    gmt_accumulated: Optional[float] = Field(None, description="GMT accumulated")
    tqi_score: Optional[float] = Field(None, description="TQI score")
    source_system: Optional[str] = Field("TMS_SMMS", description="Source system")

    status: Optional[str] = Field("PENDING", description="Task status")
    priority_score: Optional[float] = Field(50.0, description="Priority score")
    priority_tier: Optional[str] = Field("P2", description="Priority tier")
    priority_explanation: Optional[str] = Field(None, description="Priority explanation")

    requires_power_block: Optional[bool] = Field(False, description="Requires power block")
    requires_traffic_block: Optional[bool] = Field(True, description="Requires traffic block")
    requires_st_disconnection: Optional[bool] = Field(False, description="Requires S&T disconnection")
    is_shadow_eligible: Optional[bool] = Field(True, description="Shadow eligibility")
    co_activity_departments: Optional[List[str]] = Field([], description="Co-activity departments")

    machinery_required: Optional[str] = Field(None, description="Machinery required")
    speed_restriction_after_kmph: Optional[int] = Field(None, description="Speed restriction")
    tsr_duration_hours: Optional[int] = Field(None, description="TSR duration hours")

    created_by: Optional[str] = Field(None, description="Creator user ID")


class MaintenanceTaskCreate(MaintenanceTaskBase):
    """Schema for creating a maintenance task"""
    pass


class MaintenanceTaskUpdate(BaseModel):
    """Schema for updating a maintenance task"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority_score: Optional[float] = None
    priority_tier: Optional[str] = None
    priority_explanation: Optional[str] = None
    requires_power_block: Optional[bool] = None
    requires_traffic_block: Optional[bool] = None
    requires_st_disconnection: Optional[bool] = None
    is_shadow_eligible: Optional[bool] = None
    co_activity_departments: Optional[List[str]] = None
    machinery_required: Optional[str] = None
    speed_restriction_after_kmph: Optional[int] = None
    tsr_duration_hours: Optional[int] = None


class MaintenanceTaskResponse(MaintenanceTaskBase):
    """Schema for maintenance task response"""
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MaintenanceTaskListResponse(BaseSchema):
    """Schema for list of maintenance tasks"""
    tasks: list[MaintenanceTaskResponse]
    total: int
    page: Optional[int] = 1
    page_size: Optional[int] = 50


class TaskFilters(BaseModel):
    """Query filters for tasks endpoint"""
    department: Optional[str] = Field(None, description="Filter by department")
    priority_tier: Optional[str] = Field(None, description="Filter by priority tier (P1, P2, P3)")
    status: Optional[str] = Field(None, description="Filter by status")
    section_id: Optional[str] = Field(None, description="Filter by section ID")
    page: Optional[int] = Field(1, description="Page number", ge=1)
    page_size: Optional[int] = Field(50, description="Page size", ge=1, le=200)
