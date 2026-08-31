"""
Block Plan Schemas
Models for block plan endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from .base import BaseSchema


class BlockPlanBase(BaseSchema):
    """Base block plan schema"""
    plan_code: str = Field(..., description="Unique plan code")
    plan_date: datetime = Field(..., description="Plan date")
    status: str = Field("DRAFT", description="Plan status")
    total_blocks: Optional[int] = Field(0, description="Total blocks")
    total_duration_minutes: Optional[int] = Field(0, description="Total duration minutes")
    hours_saved_by_bundling: Optional[float] = Field(0.0, description="Hours saved")
    coordination_ratio_pct: Optional[float] = Field(0.0, description="Coordination ratio")
    punctuality_impact_pct: Optional[float] = Field(100.0, description="Punctuality impact")
    trains_regulated_count: Optional[int] = Field(0, description="Trains regulated count")
    total_train_delay_minutes: Optional[int] = Field(0, description="Total train delay minutes")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    approved_by: Optional[str] = Field(None, description="Approver user ID")
    approval_timestamp: Optional[datetime] = Field(None, description="Approval timestamp")
    approval_notes: Optional[str] = Field(None, description="Approval notes")


class BlockPlanCreate(BlockPlanBase):
    """Schema for creating a block plan"""
    pass


class BlockPlanUpdate(BaseModel):
    """Schema for updating a block plan"""
    status: Optional[str] = None
    total_blocks: Optional[int] = None
    total_duration_minutes: Optional[int] = None
    hours_saved_by_bundling: Optional[float] = None
    coordination_ratio_pct: Optional[float] = None
    punctuality_impact_pct: Optional[float] = None
    trains_regulated_count: Optional[int] = None
    total_train_delay_minutes: Optional[int] = None
    approved_by: Optional[str] = None
    approval_timestamp: Optional[datetime] = None
    approval_notes: Optional[str] = None


class BlockPlanResponse(BlockPlanBase):
    """Schema for block plan response"""
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BlockPlanListResponse(BaseSchema):
    """Schema for list of block plans"""
    plans: list[BlockPlanResponse]
    total: int
    page: Optional[int] = 1
    page_size: Optional[int] = 50
