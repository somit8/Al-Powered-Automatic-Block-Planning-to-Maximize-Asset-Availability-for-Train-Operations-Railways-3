"""
Windows Router
API endpoints for block windows
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from ..core import get_db, logger, not_found_exception
from ..schemas import (
    BlockWindowResponse,
    BlockWindowListResponse
)
from ..database.models import BlockWindow

router = APIRouter(prefix="/api", tags=["windows"])


@router.get("/windows", response_model=BlockWindowListResponse)
async def list_windows(
    section_id: Optional[str] = Query(None, description="Filter by section ID"),
    availability_status: Optional[str] = Query(None, description="Filter by availability status"),
    window_type: Optional[str] = Query(None, description="Filter by window type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    List block windows with filtering and pagination.

    Args:
        section_id: Filter by railway section ID
        availability_status: Filter by availability status (AVAILABLE, BOOKED, CANCELLED)
        window_type: Filter by window type (REGULAR_NIGHT, EMERGENCY, etc.)
        page: Page number (starts at 1)
        page_size: Number of items per page (max 200)
        db: Database session

    Returns:
        BlockWindowListResponse: List of block windows
    """
    logger.info(
        f"Listing windows - filters: section_id={section_id}, availability_status={availability_status}, "
        f"window_type={window_type}, page={page}, page_size={page_size}"
    )

    # Calculate offset
    offset = (page - 1) * page_size

    # Build query with filters
    query = db.query(BlockWindow)

    if section_id:
        query = query.filter(BlockWindow.section_id == section_id)

    if availability_status:
        query = query.filter(BlockWindow.availability_status == availability_status.upper())

    if window_type:
        query = query.filter(BlockWindow.window_type == window_type.upper())

    # Get total count
    total = query.count()

    # Get paginated results, sorted by window date descending
    windows = query.order_by(BlockWindow.window_date.desc()).offset(offset).limit(page_size).all()

    logger.info(f"Retrieved {len(windows)} windows out of {total} total")

    return BlockWindowListResponse(
        windows=windows,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/windows/{window_id}", response_model=BlockWindowResponse)
async def get_window(
    window_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific block window by ID.

    Args:
        window_id: Block window ID
        db: Database session

    Returns:
        BlockWindowResponse: Block window details

    Raises:
        HTTPException: 404 if window not found
    """
    logger.info(f"Fetching window: {window_id}")

    window = db.query(BlockWindow).filter(BlockWindow.id == window_id).first()

    if not window:
        logger.warning(f"Window not found: {window_id}")
        raise not_found_exception("BlockWindow", window_id)

    return window
