"""
Message Schemas
Models for message endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from .base import BaseSchema


class MessageBase(BaseSchema):
    """Base message schema"""
    sender_id: str = Field(..., description="Sender user ID")
    department: str = Field(..., description="Department")
    plan_id: Optional[str] = Field(None, description="Block plan ID")
    assignment_id: Optional[str] = Field(None, description="Plan assignment ID")
    message_text: str = Field(..., description="Message text")
    read_status: Optional[bool] = Field(False, description="Read status")


class MessageCreate(MessageBase):
    """Schema for creating a message"""
    pass


class MessageResponse(MessageBase):
    """Schema for message response"""
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class MessageListResponse(BaseSchema):
    """Schema for list of messages"""
    messages: list[MessageResponse]
    total: int
    page: Optional[int] = 1
    page_size: Optional[int] = 50
