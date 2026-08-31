"""
Messages Router
API endpoints for messages
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..core import get_db, logger, not_found_exception
from ..schemas import (
    MessageResponse,
    MessageListResponse
)
from ..database.models import Message

router = APIRouter(prefix="/api", tags=["messages"])


@router.get("/messages", response_model=MessageListResponse)
async def list_messages(
    department: Optional[str] = Query(None, description="Filter by department"),
    plan_id: Optional[str] = Query(None, description="Filter by plan ID"),
    read_status: Optional[bool] = Query(None, description="Filter by read status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    List messages with filtering and pagination.

    Args:
        department: Filter by department
        plan_id: Filter by block plan ID
        read_status: Filter by read status
        page: Page number (starts at 1)
        page_size: Number of items per page (max 200)
        db: Database session

    Returns:
        MessageListResponse: List of messages
    """
    logger.info(
        f"Listing messages - filters: department={department}, plan_id={plan_id}, "
        f"read_status={read_status}, page={page}, page_size={page_size}"
    )

    # Calculate offset
    offset = (page - 1) * page_size

    # Build query with filters
    query = db.query(Message)

    if department:
        query = query.filter(Message.department == department.upper())

    if plan_id:
        query = query.filter(Message.plan_id == plan_id)

    if read_status is not None:
        query = query.filter(Message.read_status == read_status)

    # Get total count
    total = query.count()

    # Get paginated results, sorted by created_at descending
    messages = query.order_by(Message.created_at.desc()).offset(offset).limit(page_size).all()

    logger.info(f"Retrieved {len(messages)} messages out of {total} total")

    return MessageListResponse(
        messages=messages,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/messages/{message_id}", response_model=MessageResponse)
async def get_message(
    message_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific message by ID.

    Args:
        message_id: Message ID
        db: Database session

    Returns:
        MessageResponse: Message details

    Raises:
        HTTPException: 404 if message not found
    """
    logger.info(f"Fetching message: {message_id}")

    message = db.query(Message).filter(Message.id == message_id).first()

    if not message:
        logger.warning(f"Message not found: {message_id}")
        raise not_found_exception("Message", message_id)

    return message
