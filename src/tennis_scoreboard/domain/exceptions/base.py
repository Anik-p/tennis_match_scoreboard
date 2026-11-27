from __future__ import annotations


class AppError(Exception):
    """Basic application exception"""

    status_code: int = 500
    message: str = "Internal server error"

    def __init__(self, message: str | None = None, details: str | None = None):
        self.message = message or self.message
        self.details = details
        super().__init__(self.message)


class ValidationError(AppError):
    """Input data validation errors (400)"""

    status_code: int = 400
    message: str = "Invalid input data"


class DomainError(AppError):
    """Business logic errors (400)"""

    status_code: int = 400


class NotFoundError(DomainError):
    """Resource not found (404)"""

    status_code: int = 404
    message: str = "Resource not found"


class ConflictError(DomainError):
    """State conflict, duplicates (409)"""

    status_code: int = 409


class InfrastructureError(AppError):
    """Errors in external systems and infrastructure (503 / 500)"""

    status_code: int = 503
    message: str = "The service is temporarily unavailable"
