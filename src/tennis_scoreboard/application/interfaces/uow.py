from typing import Protocol, Self, runtime_checkable

from tennis_scoreboard.application.interfaces.repositories import (
    MatchRepositoryProtocol,
    PlayerRepositoryProtocol,
)


@runtime_checkable
class AbstractUnitOfWork(Protocol):
    player_repo: PlayerRepositoryProtocol
    match_repo: MatchRepositoryProtocol

    def __enter__(self) -> Self: ...
    def __exit__(self, exc_type, exc_val, exc_tb) -> None: ...
    def flush(self) -> None: ...
