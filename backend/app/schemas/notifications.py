"""
Notification Schemas
Models for notification endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from .base import BaseSchema


class NotificationBase(BaseSchema):
    """Base notification schema"""
    user_id: str = Field(..., description="User ID")
    title: str = Field(..., description="Notification title")
    body: str = Field(..., description="Notification body")
    notification_type: Optional[str] = Field("PLAN_UPDATE", description="Notification type")
    entity_type: Optional[str] = Field(None, description="Entity type")
    entity_id: Optional[str] = Field(None, description="Entity ID")
    is_read: Optional[bool] = Field(False, description="Read status")


class NotificationCreate(NotificationBase):
    """Schema for creating a notification"""
    pass


class NotificationResponse(NotificationBase):
    """Schema for notification response"""
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationListResponse(BaseSchema):
    """Schema for list of notifications"""
    notifications: list[NotificationResponse]
    total: int
    page: Optional[int] = 1
    page_size: Optional[int] = 50
