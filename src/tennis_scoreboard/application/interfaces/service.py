from __future__ import annotations

from typing import Protocol

from tennis_scoreboard.application.dto import MatchDTO, MatchesViewDTO
from tennis_scoreboard.application.interfaces.uow import AbstractUnitOfWork


class MatchServiceProtocol(Protocol):
    def new_match(
        self, uow: AbstractUnitOfWork, name_p1: str, name_p2: str
    ) -> MatchDTO: ...
    def get_match(self, uow: AbstractUnitOfWork, uuid: str) -> MatchDTO: ...
    def get_finished_matches(
        self, uow: AbstractUnitOfWork, page: int, player_name: str | None
    ) -> MatchesViewDTO: ...
    def award_point(
        self, uow: AbstractUnitOfWork, uuid: str, winner_id: int
    ) -> MatchDTO: ...
