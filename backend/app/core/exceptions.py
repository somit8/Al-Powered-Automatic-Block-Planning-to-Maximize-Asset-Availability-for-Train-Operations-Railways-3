"""
COMPASS Custom Exceptions
Application-specific exception classes
"""

from fastapi import HTTPException, status


class CompassException(Exception):
    """Base exception for COMPASS application"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class DatabaseException(CompassException):
    """Database operation failed"""
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(message, status_code=500)


class ResourceNotFoundException(CompassException):
    """Resource not found"""
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} with identifier '{identifier}' not found"
        super().__init__(message, status_code=404)


class ValidationException(CompassException):
    """Validation error"""
    def __init__(self, message: str):
        super().__init__(message, status_code=422)


class OptimizationException(CompassException):
    """Optimization solver error"""
    def __init__(self, message: str = "Optimization failed"):
        super().__init__(message, status_code=500)


def not_found_exception(resource: str, identifier: str) -> HTTPException:
    """Create a 404 HTTPException"""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} with identifier '{identifier}' not found"
    )


def validation_exception(message: str) -> HTTPException:
    """Create a 422 HTTPException"""
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=message
    )
