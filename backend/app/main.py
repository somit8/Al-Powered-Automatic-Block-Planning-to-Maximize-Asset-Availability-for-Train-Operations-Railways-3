"""
COMPASS — Coordinated Optimal Maintenance Planning & Automated Scheduling System
FastAPI Backend Application
SIH 2026 Problem Statement 26027

Phase 4: FastAPI backend foundation with modular routers, services, and schemas.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import uvicorn

from .core import settings, logger
from .core.logging import logger
from .database.seed import seed_database, init_db
from .routers import (
    health_router,
    sections_router,
    tasks_router,
    windows_router,
    plans_router,
    messages_router,
    notifications_router,
    optimizer_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Initializes database and seeds data on startup.
    """
    logger.info("Starting COMPASS Engine API...")
    try:
        init_db()
        seed_database()
        logger.info("Database initialized and seeded successfully")
    except Exception as e:
        logger.warning(f"Database initialization: {e}")

    yield

    logger.info("Shutting down COMPASS Engine API...")


# Create FastAPI application
app = FastAPI(
    title="COMPASS Engine API",
    description="AI-Powered Automatic Block Planning to Maximize Asset Availability on Indian Railways",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed error messages"""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors(),
            "body": exc.body if hasattr(exc, 'body') else None
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.warning(f"HTTP exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "project": "COMPASS",
        "description": "Coordinated Optimal Maintenance Planning & Automated Scheduling System for Indian Railways",
        "status": "ONLINE",
        "version": settings.APP_VERSION,
        "mode": "PROTOTYPE (Synthetic Indian Railways Dataset - GZB-ALJN Section)",
        "phase": "4 - FastAPI Backend Foundation"
    }


# Include all routers
app.include_router(health_router)
app.include_router(sections_router)
app.include_router(tasks_router)
app.include_router(windows_router)
app.include_router(plans_router)
app.include_router(messages_router)
app.include_router(notifications_router)
app.include_router(optimizer_router)


def start_server(host: str = "0.0.0.0", port: int = 8000):
    """
    Start the development server using uvicorn.

    Args:
        host: Server host address
        port: Server port number
    """
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )


if __name__ == "__main__":
    start_server()