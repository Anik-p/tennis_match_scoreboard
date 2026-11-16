from __future__ import annotations

from typing import Protocol

from tennis_scoreboard.application.interfaces.uow import AbstractUnitOfWork
from tennis_scoreboard.domain.match.dto import MatchDTO, MatchesViewDTO


class MatchServiceProtocol(Protocol):
    def new_match(
        self, uow: AbstractUnitOfWork, name_p1: str, name_p2: str
    ) -> MatchDTO:
        pass

    def get_match(self, uow: AbstractUnitOfWork, uuid: str) -> MatchDTO:
        pass

    def get_finished_matches(
        self, uow: AbstractUnitOfWork, page: int, player_name: str | None
    ) -> MatchesViewDTO:
        pass

    def award_point(
        self, uow: AbstractUnitOfWork, uuid: str, winner_id: str
    ) -> MatchDTO:
        pass
