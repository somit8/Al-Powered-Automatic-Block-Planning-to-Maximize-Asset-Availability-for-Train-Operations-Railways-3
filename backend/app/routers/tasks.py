"""
Tasks Router
API endpoints for maintenance tasks
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..core import get_db, logger, not_found_exception
from ..schemas import (
    MaintenanceTaskResponse,
    MaintenanceTaskListResponse
)
from ..database.models import MaintenanceTask

router = APIRouter(prefix="/api", tags=["tasks"])


@router.get("/tasks", response_model=MaintenanceTaskListResponse)
async def list_tasks(
    department: Optional[str] = Query(None, description="Filter by department (ENGINEERING, S_AND_T, TRACTION)"),
    priority_tier: Optional[str] = Query(None, description="Filter by priority tier (P1, P2, P3)"),
    status: Optional[str] = Query(None, description="Filter by status (PENDING, SCHEDULED, COMPLETED)"),
    section_id: Optional[str] = Query(None, description="Filter by section ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    List maintenance tasks with filtering and pagination.

    Args:
        department: Filter by department (ENGINEERING, S_AND_T, TRACTION)
        priority_tier: Filter by priority tier (P1, P2, P3)
        status: Filter by status (PENDING, SCHEDULED, COMPLETED)
        section_id: Filter by railway section ID
        page: Page number (starts at 1)
        page_size: Number of items per page (max 200)
        db: Database session

    Returns:
        MaintenanceTaskListResponse: List of maintenance tasks
    """
    logger.info(
        f"Listing tasks - filters: department={department}, priority_tier={priority_tier}, "
        f"status={status}, section_id={section_id}, page={page}, page_size={page_size}"
    )

    # Calculate offset
    offset = (page - 1) * page_size

    # Build query with filters
    query = db.query(MaintenanceTask)

    if department:
        query = query.filter(MaintenanceTask.department == department.upper())

    if priority_tier:
        query = query.filter(MaintenanceTask.priority_tier == priority_tier.upper())

    if status:
        query = query.filter(MaintenanceTask.status == status.upper())

    if section_id:
        query = query.filter(MaintenanceTask.section_id == section_id)

    # Get total count
    total = query.count()

    # Get paginated results, sorted by priority score descending
    tasks = query.order_by(MaintenanceTask.priority_score.desc()).offset(offset).limit(page_size).all()

    logger.info(f"Retrieved {len(tasks)} tasks out of {total} total")

    return MaintenanceTaskListResponse(
        tasks=tasks,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/tasks/{task_id}", response_model=MaintenanceTaskResponse)
async def get_task(
    task_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific maintenance task by ID.

    Args:
        task_id: Maintenance task ID or task code
        db: Database session

    Returns:
        MaintenanceTaskResponse: Maintenance task details

    Raises:
        HTTPException: 404 if task not found
    """
    logger.info(f"Fetching task: {task_id}")

    # Try to find by ID or task code
    task = db.query(MaintenanceTask).filter(
        (MaintenanceTask.id == task_id) | (MaintenanceTask.task_code == task_id)
    ).first()

    if not task:
        logger.warning(f"Task not found: {task_id}")
        raise not_found_exception("MaintenanceTask", task_id)

    return task
