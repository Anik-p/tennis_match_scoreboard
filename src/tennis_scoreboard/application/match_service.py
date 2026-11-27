from __future__ import annotations

from sqlalchemy.exc import OperationalError

from tennis_scoreboard.application.constants import MATCHES_PER_PAGE
from tennis_scoreboard.application.dto import MatchDTO, MatchesViewDTO
from tennis_scoreboard.application.interfaces.uow import AbstractUnitOfWork
from tennis_scoreboard.application.mapper import MapperMatch
from tennis_scoreboard.domain.exceptions import (
    InvalidScoreTransitionError,
    MatchNotFoundError,
    PlayerAlreadyExistsError,
    PlayerIdNotFoundError,
)
from tennis_scoreboard.domain.match.entity import Match
from tennis_scoreboard.domain.match.score import Score
from tennis_scoreboard.domain.player.entity import Player


class MatchService:
    def new_match(
        self, uow: AbstractUnitOfWork, name_p1: str, name_p2: str
    ) -> MatchDTO:
        player_1 = uow.player_repo.get_by_name(name_p1)
        player_2 = uow.player_repo.get_by_name(name_p2)
        if player_1 is None:
            player_1 = Player.create(name_p1)
            try:
                uow.player_repo.create_player(player_1)
            except OperationalError:
                raise PlayerAlreadyExistsError(player_1.name) from None
        if player_2 is None:
            player_2 = Player.create(name_p2)
            try:
                uow.player_repo.create_player(player_2)
            except OperationalError:
                raise PlayerAlreadyExistsError(player_2.name) from None
        uow.flush()
        match_ = Match.create(player_1.id, player_2.id)
        uow.match_repo.add(match_)
        return MapperMatch.to_dto(match_, player_1.name, player_2.name)

    def get_match(self, uow: AbstractUnitOfWork, uuid: str) -> MatchDTO:
        if not uuid:
            raise MatchNotFoundError()
        match_: Match = uow.match_repo.get_match_by_uuid(uuid)
        if match_ is None:
            raise MatchNotFoundError()
        players = uow.player_repo.get_by_ids([match_.player1_id, match_.player2_id])
        if len(players) != 2:
            raise PlayerIdNotFoundError()
        players_map = {player.id: player.name for player in players}
        return MapperMatch.to_dto(
            match_,
            players_map.get(match_.player1_id),
            players_map.get(match_.player2_id),
            players_map.get(match_.winner_id, None),
        )

    def get_finished_matches(
        self, uow: AbstractUnitOfWork, pages: int, player_name: str | None
    ) -> MatchesViewDTO:
        matches, total = uow.match_repo.get_finished(
            player_name, pages, MATCHES_PER_PAGE
        )
        pages = max(1, -(-total // MATCHES_PER_PAGE))
        players_id = set()
        for match_ in matches:
            players_id.add(match_.player1_id)
            players_id.add(match_.player2_id)
        players = uow.player_repo.get_by_ids(list(players_id))
        players_map = {player.id: player.name for player in players}
        player_dto = MapperMatch.to_list_dto(matches, players_map)
        return MapperMatch.to_view(player_dto, total, pages)

    def award_point(
        self, uow: AbstractUnitOfWork, uuid: str, winner_id: int
    ) -> MatchDTO:
        match_: Match = uow.match_repo.get_match_by_uuid(uuid)
        if not match_:
            raise MatchNotFoundError()
        if winner_id not in (match_.player1_id, match_.player2_id):
            raise InvalidScoreTransitionError("no winner id in the match")
        updated_score: Score = match_.score.award_point(winner_id, match_.player1_id)
        match_.apply_score(updated_score, winner_id)
        uow.match_repo.add(match_)
        players = uow.player_repo.get_by_ids([match_.player1_id, match_.player2_id])
        if len(players) != 2:
            raise PlayerIdNotFoundError()
        players_map = {player.id: player.name for player in players}
        return MapperMatch.to_dto(
            match_,
            players_map.get(match_.player1_id),
            players_map.get(match_.player2_id),
            players_map.get(match_.winner_id, None),
        )
