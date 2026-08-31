"""
COMPASS Pydantic Schemas
Request/response models for API endpoints
"""

from .base import BaseSchema, IDSchema
from .health import HealthResponse
from .sections import (
    RailwaySectionBase,
    RailwaySectionCreate,
    RailwaySectionUpdate,
    RailwaySectionResponse,
    RailwaySectionListResponse
)
from .tasks import (
    MaintenanceTaskBase,
    MaintenanceTaskCreate,
    MaintenanceTaskUpdate,
    MaintenanceTaskResponse,
    MaintenanceTaskListResponse,
    TaskFilters
)
from .windows import (
    BlockWindowBase,
    BlockWindowCreate,
    BlockWindowUpdate,
    BlockWindowResponse,
    BlockWindowListResponse
)
from .plans import (
    BlockPlanBase,
    BlockPlanCreate,
    BlockPlanUpdate,
    BlockPlanResponse,
    BlockPlanListResponse
)
from .messages import (
    MessageBase,
    MessageCreate,
    MessageResponse,
    MessageListResponse
)
from .notifications import (
    NotificationBase,
    NotificationCreate,
    NotificationResponse,
    NotificationListResponse
)

__all__ = [
    "BaseSchema",
    "IDSchema",
    "HealthResponse",
    "RailwaySectionBase",
    "RailwaySectionCreate",
    "RailwaySectionUpdate",
    "RailwaySectionResponse",
    "RailwaySectionListResponse",
    "MaintenanceTaskBase",
    "MaintenanceTaskCreate",
    "MaintenanceTaskUpdate",
    "MaintenanceTaskResponse",
    "MaintenanceTaskListResponse",
    "TaskFilters",
    "BlockWindowBase",
    "BlockWindowCreate",
    "BlockWindowUpdate",
    "BlockWindowResponse",
    "BlockWindowListResponse",
    "BlockPlanBase",
    "BlockPlanCreate",
    "BlockPlanUpdate",
    "BlockPlanResponse",
    "BlockPlanListResponse",
    "MessageBase",
    "MessageCreate",
    "MessageResponse",
    "MessageListResponse",
    "NotificationBase",
    "NotificationCreate",
    "NotificationResponse",
    "NotificationListResponse"
]
