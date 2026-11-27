from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from tennis_scoreboard.domain.enums.match_point import (
    AD_IN,
    AD_OUT,
    FIFTEEN,
    FORTY,
    LOVE,
    THIRTY,
)
from tennis_scoreboard.domain.enums.match_status import GameStatus

POINTS_DISPLAY = {
    0: LOVE,
    1: FIFTEEN,
    2: THIRTY,
    3: FORTY,
}


@dataclass
class PlayersDTO:
    name_p1: str
    name_p2: str
    winner: str


@dataclass
class MatchDTO:
    uuid: str
    player1_id: int
    player2_id: int
    player1: str
    player2: str
    winner: str | None
    sets: list[int]
    games: list[int]
    points: list[str | int]
    match_status: StrEnum
    game_status: str


@dataclass
class FinishedMatchDTO:
    player1: str
    player2: str
    winner: str | None


@dataclass
class MatchesViewDTO:
    matches: list
    total: int
    pages: int


def format_points(points: int, opponent_points: int, game_status: GameStatus) -> str:

    if game_status == GameStatus.DEUCE:
        if points == opponent_points:
            return FORTY
        elif points > opponent_points:
            return AD_IN
        else:
            return AD_OUT

    if game_status == GameStatus.TIEBREAK:
        return str(points)

    return POINTS_DISPLAY.get(points, str(points))
