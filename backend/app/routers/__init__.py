"""
COMPASS Routers Package
Modular API routers for different endpoints
"""

from .health import router as health_router
from .sections import router as sections_router
from .tasks import router as tasks_router
from .windows import router as windows_router
from .plans import router as plans_router
from .messages import router as messages_router
from .notifications import router as notifications_router
from .optimizer import router as optimizer_router

__all__ = [
    "health_router",
    "sections_router",
    "tasks_router",
    "windows_router",
    "plans_router",
    "messages_router",
    "notifications_router",
    "optimizer_router"
]
