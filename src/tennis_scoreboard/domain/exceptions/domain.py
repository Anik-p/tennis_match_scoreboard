from __future__ import annotations

from tennis_scoreboard.domain.exceptions.base import (
    ConflictError,
    DomainError,
    NotFoundError,
)


class PlayerIdNotFoundError(NotFoundError):
    message = "Player ID not found"


class MatchNotFoundError(NotFoundError):
    message = "Match not found in database"


class PlayerAlreadyExistsError(ConflictError):
    def __init__(self, nickname: str):
        super().__init__(f"Player name ('{nickname}') already exists")


class InvalidScoreTransitionError(DomainError):
    def __init__(self, error: str | None = None):
        message = "Unexpected score transition error"
        if error:
            message += f": {error}"
        super().__init__(message)
