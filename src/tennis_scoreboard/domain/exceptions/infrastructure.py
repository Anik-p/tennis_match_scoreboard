from __future__ import annotations

from tennis_scoreboard.domain.exceptions.base import AppError, InfrastructureError


class DatabaseUnavailableError(InfrastructureError):
    message = "Database unavailable"


class DatabaseError(AppError):
    """Base error for all database-related failures (500)"""

    status_code: int = 500
    message = "Database error"


class DatabaseOperationError(DatabaseError):
    def __init__(self, operation: str):
        super().__init__(f"Database operation error: {operation}")


class DataValidatorError(InfrastructureError):
    def __init__(self, missing_file: str | None = None):
        message = "Validator data missing"
        if missing_file:
            message += f". Missing file: '{missing_file}'"
        super().__init__(message)
