from dataclasses import dataclass
from domain.enums.match_status import MatchStatus, GameStatus
from domain.exceptions import InvalidScoreTransitionError

@dataclass(frozen=True)
class Score:
    points_p1: int = 0
    points_p2: int = 0
    games_p1: int = 0
    games_p2: int = 0
    sets_p1: int = 0
    sets_p2: int = 0
    game_status: GameStatus = GameStatus.GAME
    match_status: MatchStatus = MatchStatus.ONGOING

    def to_dict(self) -> dict:
        return {
            "points_p1": self.points_p1,
            "points_p2": self.points_p2,
            "games_p1": self.games_p1,
            "games_p2": self.games_p2,
            "sets_p1": self.sets_p1,
            "sets_p2": self.sets_p2,
            "game_status": self.game_status.value,
            "match_status": self.match_status.value,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Score":
        return cls(
            points_p1=data.get("points_p1", 0),
            points_p2=data.get("points_p2", 0),
            games_p1=data.get("games_p1", 0),
            games_p2=data.get("games_p2", 0),
            sets_p1=data.get("sets_p1", 0),
            sets_p2=data.get("sets_p2", 0),
            game_status=GameStatus(data.get("game_status", "GAME")),
            match_status=MatchStatus(data.get("match_status", "ONGOING")),
        )
    
    def award_point(self, winner_id: int, p1_id: int) -> "Score":
        if self.match_status == MatchStatus.FINISHED:
            raise InvalidScoreTransitionError("Нельзя изменять счет в завершенном матче")

        is_p1 = (winner_id == p1_id)
        new_points_p1 = self.points_p1 + (1 if is_p1 else 0)
        new_points_p2 = self.points_p2 + (0 if is_p1 else 1)

        if self.game_status == GameStatus.TIEBREAK:
            return self._handle_tiebreak(new_points_p1, new_points_p2, is_p1)

        return self._handle_regular_game(new_points_p1, new_points_p2, is_p1)

    def _handle_tiebreak(self, points_p1: int, points_p2: int, is_p1: bool) -> "Score":
        if self._is_win_tiebreak(points_p1, points_p2):
            return self._win_game(is_p1)
        return Score(
            points_p1=points_p1,
            points_p2=points_p2,
            games_p1=self.games_p1,
            games_p2=self.games_p2,
            sets_p1=self.sets_p1,
            sets_p2=self.sets_p2,
            game_status=GameStatus.TIEBREAK,
            match_status=self.match_status,
        )

    def _handle_regular_game(self, points_p1: int, points_p2: int, is_p1: bool) -> "Score":

        if self._is_win_game(points_p1, points_p2):
            return self._win_game(is_p1)
        
        game_status = self._calculate_game_status(points_p1, points_p2)
        if game_status == GameStatus.DEUCE:
            if is_p1 and points_p1 < points_p2:
                points_p1, points_p2 = 3, 3
        
        return Score(
            points_p1=points_p1,
            points_p2=points_p2,
            games_p1=self.games_p1,
            games_p2=self.games_p2,
            sets_p1=self.sets_p1,
            sets_p2=self.sets_p2,
            game_status=game_status,
            match_status=self.match_status,
        )

    def _calculate_game_status(self, points_p1: int, points_p2: int) -> GameStatus:
        if points_p1 >= 3 and points_p2 >= 3 and abs(points_p1 - points_p2) <= 1:
            return GameStatus.DEUCE
        return GameStatus.GAME

    def _win_game(self, is_p1: bool) -> "Score":
        game_p1 = self.games_p1 + (1 if is_p1 else 0)
        game_p2 = self.games_p2 + (0 if is_p1 else 1)

        if self._is_win_set(game_p1, game_p2):
            return self._win_set(is_p1)

        return Score(
            points_p1=0,
            points_p2=0,
            games_p1=game_p1,
            games_p2=game_p2,
            sets_p1=self.sets_p1,
            sets_p2=self.sets_p2,
            game_status=GameStatus.TIEBREAK if self._is_tiebreak(game_p1, game_p2) else GameStatus.GAME,
            match_status=MatchStatus.ONGOING,)
    
    def _win_set(self, is_p1: bool) -> "Score":
        set_p1 = self.sets_p1 + (1 if is_p1 else 0)
        set_p2 = self.sets_p2 + (0 if is_p1 else 1)

        if self._is_win_match(set_p1, set_p2):
            return Score(
                    points_p1=0,
                    points_p2=0,
                    games_p1=0,
                    games_p2=0,
                    sets_p1=set_p1,
                    sets_p2=set_p2,
                    game_status=GameStatus.GAME,
                    match_status=MatchStatus.FINISHED,)

        return Score(
            points_p1=0,
            points_p2=0,
            games_p1=0,
            games_p2=0,
            sets_p1=set_p1,
            sets_p2=set_p2,
            game_status=GameStatus.GAME,
            match_status=MatchStatus.ONGOING,)

    def _is_tiebreak(self, games_p1: int, games_2: int) -> bool:
        return games_p1 == 6 and games_2 == 6
    
    def _is_win_match(self, set_p1, set_p2) -> bool:
        return set_p1 >= 2 or set_p2 >= 2

    def _is_win_game(self, points_p1: int, points_p2: int) -> bool:
        return (points_p1 >= 4 and points_p1 - points_p2 >= 2) or \
               (points_p2 >= 4 and points_p2 - points_p1 >= 2)

    def _is_win_tiebreak(self, points_p1: int, points_p2: int) -> bool:
        return (points_p1 >= 7 and points_p1 - points_p2 >= 2) or \
               (points_p2 >= 7 and points_p2 - points_p1 >= 2)

    def _is_win_set(self, games_p1: int, games_p2: int) -> bool:
        return (games_p1 >= 6 and games_p1 - games_p2 >= 2) or \
               (games_p2 >= 6 and games_p2 - games_p1 >= 2) or \
               (games_p1 == 7 and games_p2 == 6 or games_p2 == 7 and games_p1 == 6)

    #0  15  30  40  (game, [ad, out]) -> game
    #0  1   2   3   4