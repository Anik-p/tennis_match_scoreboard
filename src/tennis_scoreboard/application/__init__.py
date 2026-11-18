from tennis_scoreboard.application.interfaces.repositories import (
    MatchRepositoryProtocol,
    PlayerRepositoryProtocol,
)
from tennis_scoreboard.application.interfaces.uow import AbstractUnitOfWork

__all__ = [
    "AbstractUnitOfWork",
    "MatchRepositoryProtocol",
    "PlayerRepositoryProtocol",
]
