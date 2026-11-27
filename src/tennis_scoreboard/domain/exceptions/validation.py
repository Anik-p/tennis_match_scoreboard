from __future__ import annotations

from tennis_scoreboard.domain.exceptions.base import ValidationError


class MissingRequiredFieldError(ValidationError):
    message = "Required form field is empty"


class IncorrectInputNameError(ValidationError):
    def __init__(self, params: str | None = None):
        message = "The nickname input is invalid"
        if params:
            message += f": {params}"
        super().__init__(message)
