from __future__ import annotations

from typing import Self

from sqlalchemy.orm import Session, sessionmaker

from tennis_scoreboard.application.interfaces import (
    AbstractUnitOfWork,
    MatchRepositoryProtocol,
    PlayerRepositoryProtocol,
)


class SQLAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(
        self,
        session_factory: sessionmaker,
        player_repo_factory: PlayerRepositoryProtocol,
        match_repo_factory: MatchRepositoryProtocol,
    ):

        self._session_factory = session_factory
        self._player_repo_factory = player_repo_factory
        self._match_repo_factory = match_repo_factory
        self.session: Session | None = None
        self.player_repo: PlayerRepositoryProtocol | None = None
        self.match_repo: MatchRepositoryProtocol | None = None

    def __enter__(self) -> Self:
        self.session = self._session_factory()
        self.player_repo = self._player_repo_factory(self.session)
        self.match_repo = self._match_repo_factory(self.session)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        try:
            if exc_type is None:
                self.session.commit()
            else:
                self.session.rollback()
        finally:
            self.session.close()
            self.session = None

    def flush(self) -> None:
        self.session.flush()
