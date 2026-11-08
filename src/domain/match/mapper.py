from domain.match.dto import MatchDTO, FinishedMatchDTO, MatchesViewDTO, PlayersDTO, format_points
from domain.match.entity import Match
from domain.match.score import Score

class MapperMatch:

    @staticmethod
    def to_view(player_dto: list[PlayersDTO], total: int, page: int):
        return MatchesViewDTO(matchs=[FinishedMatchDTO(player1=row.name_p1,
                                                      player2=row.name_p2,
                                                      winner=row.winner)                             
                                    for row in player_dto],
                             total=total,
                             page=page)
    
    @staticmethod
    def to_dto(match_: Match, name_p1: str, name_p2: str, winner_name: str | None=None) -> MatchDTO:
        score = match_.score
        point_p1 = format_points(score.points_p1, score.points_p2, score.game_status)
        point_p2 = format_points(score.points_p2, score.points_p1, score.game_status)
        return MatchDTO(
                uuid=match_.uuid,
                player1_id=match_.player1_id,
                player2_id=match_.player2_id,
                player1=name_p1,
                player2=name_p2,
                winner=winner_name,
                sets=[score.sets_p1, score.sets_p2],
                games=[score.games_p1, score.games_p2],
                points=[point_p1, point_p2],
                match_status=score.match_status,
                game_status=score.game_status,
                )

    @staticmethod
    def to_list_dto(matchs: list[Match], players_map: dict[int, str]) -> list[PlayersDTO]:
        dto = []
        for match_ in matchs:
            pl1_name = players_map.get(match_.player1_id, "No data")
            pl2_name = players_map.get(match_.player2_id, "No data")
            winner_name = players_map.get(match_.winner_id, "No data")
            dto.append(PlayersDTO(pl1_name, pl2_name, winner_name))
        return dto
