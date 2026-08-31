"""
Sections Router
API endpoints for railway sections
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..core import get_db, logger, not_found_exception
from ..schemas import (
    RailwaySectionResponse,
    RailwaySectionListResponse
)
from ..database.models import RailwaySection

router = APIRouter(prefix="/api", tags=["sections"])


@router.get("/sections", response_model=RailwaySectionListResponse)
async def list_sections(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    List all railway sections with pagination.

    Args:
        page: Page number (starts at 1)
        page_size: Number of items per page (max 200)
        db: Database session

    Returns:
        RailwaySectionListResponse: List of railway sections
    """
    logger.info(f"Listing sections - page: {page}, page_size: {page_size}")

    # Calculate offset
    offset = (page - 1) * page_size

    # Query sections
    query = db.query(RailwaySection)

    # Get total count
    total = query.count()

    # Get paginated results
    sections = query.offset(offset).limit(page_size).all()

    logger.info(f"Retrieved {len(sections)} sections out of {total} total")

    return RailwaySectionListResponse(
        sections=sections,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/sections/{section_id}", response_model=RailwaySectionResponse)
async def get_section(
    section_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific railway section by ID.

    Args:
        section_id: Railway section ID or section code
        db: Database session

    Returns:
        RailwaySectionResponse: Railway section details

    Raises:
        HTTPException: 404 if section not found
    """
    logger.info(f"Fetching section: {section_id}")

    # Try to find by ID or section code
    section = db.query(RailwaySection).filter(
        (RailwaySection.id == section_id) | (RailwaySection.section_code == section_id)
    ).first()

    if not section:
        logger.warning(f"Section not found: {section_id}")
        raise not_found_exception("RailwaySection", section_id)

    return section
