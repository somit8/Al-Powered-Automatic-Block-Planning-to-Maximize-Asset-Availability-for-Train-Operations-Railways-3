"""
Plans Router
API endpoints for block plans
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from ..core import get_db, logger, not_found_exception
from ..schemas import (
    BlockPlanResponse,
    BlockPlanListResponse
)
from ..database.models import BlockPlan

router = APIRouter(prefix="/api", tags=["plans"])


@router.get("/plans", response_model=BlockPlanListResponse)
async def list_plans(
    status: Optional[str] = Query(None, description="Filter by status (DRAFT, APPROVED, EXECUTED)"),
    plan_date: Optional[str] = Query(None, description="Filter by plan date (YYYY-MM-DD)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    List block plans with filtering and pagination.

    Args:
        status: Filter by status (DRAFT, APPROVED, EXECUTED)
        plan_date: Filter by plan date (YYYY-MM-DD format)
        page: Page number (starts at 1)
        page_size: Number of items per page (max 200)
        db: Database session

    Returns:
        BlockPlanListResponse: List of block plans
    """
    logger.info(
        f"Listing plans - filters: status={status}, plan_date={plan_date}, "
        f"page={page}, page_size={page_size}"
    )

    # Calculate offset
    offset = (page - 1) * page_size

    # Build query with filters
    query = db.query(BlockPlan)

    if status:
        query = query.filter(BlockPlan.status == status.upper())

    if plan_date:
        try:
            date_obj = datetime.strptime(plan_date, "%Y-%m-%d")
            query = query.filter(BlockPlan.plan_date >= date_obj)
        except ValueError:
            logger.warning(f"Invalid date format: {plan_date}")

    # Get total count
    total = query.count()

    # Get paginated results, sorted by plan date descending
    plans = query.order_by(BlockPlan.plan_date.desc()).offset(offset).limit(page_size).all()

    logger.info(f"Retrieved {len(plans)} plans out of {total} total")

    return BlockPlanListResponse(
        plans=plans,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/plans/{plan_id}", response_model=BlockPlanResponse)
async def get_plan(
    plan_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific block plan by ID.

    Args:
        plan_id: Block plan ID or plan code
        db: Database session

    Returns:
        BlockPlanResponse: Block plan details

    Raises:
        HTTPException: 404 if plan not found
    """
    logger.info(f"Fetching plan: {plan_id}")

    # Try to find by ID or plan code
    plan = db.query(BlockPlan).filter(
        (BlockPlan.id == plan_id) | (BlockPlan.plan_code == plan_id)
    ).first()

    if not plan:
        logger.warning(f"Plan not found: {plan_id}")
        raise not_found_exception("BlockPlan", plan_id)

    return plan
