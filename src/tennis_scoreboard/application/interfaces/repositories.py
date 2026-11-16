from __future__ import annotations

from typing import Any, Protocol

from sqlalchemy.orm import Session

from tennis_scoreboard.domain.match.entity import Match
from tennis_scoreboard.domain.player.entity import Player


class PlayerRepositoryProtocol(Protocol):
    def __init__(self, session: Session):
        pass

    def get_names_by_id(self, pl_ids: list[int]) -> list[Player] | list:
        pass

    def get_name_by_id(self, pl_id: int) -> Player | None:
        pass

    def get_by_name(self, name: str) -> Any | None:
        pass

    def create_player(self, player: Any) -> None:
        pass


class MatchRepositoryProtocol(Protocol):
    def __init__(self, session: Session):
        pass

    def add(self, match: Any) -> None:
        pass

    def get_match_by_uuid(self, uuid: str) -> Any | None:
        pass

    def get_finished(
        self, player_name: str | None, page: int, per_page: int
    ) -> tuple[list[Match], int]:
        pass

    def flush(self) -> None:
        pass


class PlayerRepoFactory(Protocol):
    def __call__(self, session: Session) -> PlayerRepositoryProtocol:
        pass


class MatchRepoFactory(Protocol):
    def __call__(self, session: Session) -> MatchRepositoryProtocol:
        pass
