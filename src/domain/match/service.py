from typing import TYPE_CHECKING
from domain.exceptions import MatchNotFoundError
from domain.player.entity import Player
from domain.match.mapper import MapperMatch
from domain.match.entity import Match
from domain.match.score import Score
from domain.match.dto import MatchDTO, MatchesViewDTO
from domain.enums.match_status import MatchStatus

if TYPE_CHECKING:
    from application.interfaces.uow import AbstractUnitOfWork

class MatchService:
    MATCHES_PER_PAGE = 5

    def new_match(  self,
                    uow: AbstractUnitOfWork,
                    name_p1: str,
                    name_p2: str) -> MatchDTO:
        player_1 = uow.player_repo.get_by_name(name_p1)
        player_2 = uow.player_repo.get_by_name(name_p2)
        if player_1 is None:
            player_1 = Player.create(name_p1)
            uow.player_repo.create_player(player_1)
        if player_2 is None:
            player_2 = Player.create(name_p2)
            uow.player_repo.create_player(player_2)
        uow.match_repo.flush()
        match_ = Match.create(player_1.id, player_2.id)
        uow.match_repo.add(match_)
        return MapperMatch.to_dto(match_, player_1.name, player_2.name)
    
    def get_match(self, uow: AbstractUnitOfWork, uuid: str) -> MatchDTO:
        if not uuid:
            raise MatchNotFoundError() 
        match_: Match = uow.match_repo.get_match_by_uuid(uuid)
        if match_ is None:
            raise MatchNotFoundError()
        p1 = uow.player_repo.get_name_by_id(match_.player1_id)
        p2 = uow.player_repo.get_name_by_id(match_.player2_id)
        winner = p1.name if match_.player1_id == p1.id else p2.name
        return MapperMatch.to_dto(match_, p1.name, p2.name, winner)

    def get_finished_matches( self,
                              uow: AbstractUnitOfWork,
                              page: int,
                              player_name: str | None) -> MatchesViewDTO:
        matchs, total = uow.match_repo.get_finished(player_name, page, self.MATCHES_PER_PAGE)
        pages = max(1, -(-total // self.MATCHES_PER_PAGE))
        players_id = set()
        for match_ in matchs:
            players_id.add(match_.player1_id)
            players_id.add(match_.player2_id)
        players = uow.player_repo.get_names_by_id(list(players_id))
        players_map = {player.id: player.name for player in players}
        player_dto = MapperMatch.to_list_dto(matchs, players_map)
        return MapperMatch.to_view(player_dto, total, pages)
    
    def award_point( self,
                     uow: AbstractUnitOfWork,
                     uuid: str,
                     winner_id: str) -> MatchDTO:
        match_: Match = uow.match_repo.get_match_by_uuid(uuid)
        if not match_:
            raise MatchNotFoundError()
        winner_id = int(winner_id)
        updated_score: Score = match_.score.award_point(winner_id, match_.player1_id)
        match_.apply_score(updated_score, winner_id)
        new_match = Match(
            id=match_.id,
            uuid=match_.uuid,
            player1_id=match_.player1_id,
            player2_id=match_.player2_id,
            score=updated_score,
            status=updated_score.match_status,
            winner_id=updated_score.match_status,
        )
        uow.match_repo.add(match_)
        p1 = uow.player_repo.get_name_by_id(match_.player1_id)
        p2 = uow.player_repo.get_name_by_id(match_.player2_id)
        winner = p1.name if new_match.player1_id == p1.id else p2.name
        return MapperMatch.to_dto(new_match, p1.name, p2.name, winner)
