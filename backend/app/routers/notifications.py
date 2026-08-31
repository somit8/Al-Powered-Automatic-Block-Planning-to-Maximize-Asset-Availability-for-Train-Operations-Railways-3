"""
Notifications Router
API endpoints for notifications
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..core import get_db, logger, not_found_exception
from ..schemas import (
    NotificationResponse,
    NotificationListResponse
)
from ..database.models import Notification

router = APIRouter(prefix="/api", tags=["notifications"])


@router.get("/notifications", response_model=NotificationListResponse)
async def list_notifications(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    is_read: Optional[bool] = Query(None, description="Filter by read status"),
    notification_type: Optional[str] = Query(None, description="Filter by notification type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    List notifications with filtering and pagination.

    Args:
        user_id: Filter by user ID
        is_read: Filter by read status
        notification_type: Filter by notification type
        page: Page number (starts at 1)
        page_size: Number of items per page (max 200)
        db: Database session

    Returns:
        NotificationListResponse: List of notifications
    """
    logger.info(
        f"Listing notifications - filters: user_id={user_id}, is_read={is_read}, "
        f"notification_type={notification_type}, page={page}, page_size={page_size}"
    )

    # Calculate offset
    offset = (page - 1) * page_size

    # Build query with filters
    query = db.query(Notification)

    if user_id:
        query = query.filter(Notification.user_id == user_id)

    if is_read is not None:
        query = query.filter(Notification.is_read == is_read)

    if notification_type:
        query = query.filter(Notification.notification_type == notification_type.upper())

    # Get total count
    total = query.count()

    # Get paginated results, sorted by created_at descending
    notifications = query.order_by(Notification.created_at.desc()).offset(offset).limit(page_size).all()

    logger.info(f"Retrieved {len(notifications)} notifications out of {total} total")

    return NotificationListResponse(
        notifications=notifications,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/notifications/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific notification by ID.

    Args:
        notification_id: Notification ID
        db: Database session

    Returns:
        NotificationResponse: Notification details

    Raises:
        HTTPException: 404 if notification not found
    """
    logger.info(f"Fetching notification: {notification_id}")

    notification = db.query(Notification).filter(Notification.id == notification_id).first()

    if not notification:
        logger.warning(f"Notification not found: {notification_id}")
        raise not_found_exception("Notification", notification_id)

    return notification
