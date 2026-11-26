from __future__ import annotations

from typing import Protocol

from tennis_scoreboard.domain.match.entity import Match
from tennis_scoreboard.domain.player.entity import Player


class PlayerRepositoryProtocol(Protocol):
    def get_by_ids(self, pl_ids: list[int]) -> list[Player]: ...
    def get_by_name(self, name: str) -> Player | None: ...
    def create_player(self, player: Player) -> None: ...


class MatchRepositoryProtocol(Protocol):
    def add(self, match: Match) -> None: ...
    def get_match_by_uuid(self, uuid: str) -> Match | None: ...
    def get_finished(
        self, player_name: str | None, page: int, per_page: int
    ) -> tuple[list[Match], int]: ...
