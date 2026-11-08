from typing import Protocol, runtime_checkable
from application.interfaces.repositoies import (PlayerRepositoryProtocol,
                                                    MatchRepositoryProtocol)

@runtime_checkable
class AbstractUnitOfWork(Protocol):

    player_repo: PlayerRepositoryProtocol
    match_repo: MatchRepositoryProtocol

    def __enter__(self) -> AbstractUnitOfWork:
        pass

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        pass