import pytest
from domain.match.score import Score
from domain.enums.match_status import MatchStatus, GameStatus

def test_initial_score(sample_score):
    assert sample_score.points_p1 == 0
    assert sample_score.points_p2 == 0
    assert sample_score.game_status == GameStatus.GAME
    assert sample_score.match_status == MatchStatus.ONGOING

@pytest.mark.parametrize(
        "winner_id,p1_id,expected_p1,expected_p2",
        [
            (1, 1, 1, 0),  # P1 выиграл
            (2, 1, 0, 1),  # P2 выиграл
        ],
    )
def test_award_point(winner_id, p1_id, expected_p1, expected_p2):
    score = Score()
    new_score = score.award_point(winner_id, p1_id)
    assert new_score.points_p1 == expected_p1
    assert new_score.points_p2 == expected_p2

def test_score_is_immutable(sample_score):
    new_score = sample_score.award_point(1, 1)
    assert sample_score.points_p1 == 0
    assert new_score.points_p1 == 1

@pytest.mark.parametrize(
        "initial_p1,initial_p2,winner,expected_games_p1,expected_games_p2",
        [
            (3, 0, 1, 1, 0),  # 4:0 -> гейм P1
            (3, 1, 1, 1, 0),  # 4:1 -> гейм P1
            (3, 2, 1, 1, 0),  # 4:2 -> гейм P1
            (0, 3, 2, 0, 1),  # 0:4 -> гейм P2
            (2, 3, 2, 0, 1),  # 2:4 -> гейм P2
        ],
    )
def test_win_game_scenarios(initial_p1, initial_p2, winner, expected_games_p1, expected_games_p2):
    score = Score(points_p1=initial_p1, points_p2=initial_p2)
    new_score = score.award_point(winner, 1)
    assert new_score.games_p1 == expected_games_p1
    assert new_score.games_p2 == expected_games_p2
    assert new_score.points_p1 == 0
    assert new_score.points_p2 == 0

@pytest.mark.parametrize(
        "points_p1,points_p2,winner,expected_status",
        [
            (3, 3, 1, GameStatus.DEUCE),   # 4:3 -> AD_IN
            (3, 3, 2, GameStatus.DEUCE),  # 3:4 -> AD_OUT
            (4, 3, 2, GameStatus.DEUCE),   # 4:4 -> DEUCE
            (3, 4, 1, GameStatus.DEUCE),   # 4:4 -> DEUCE
        ],
    )
def test_deuce_transitions(points_p1, points_p2, winner, expected_status):
    score = Score(points_p1=points_p1, points_p2=points_p2)
    new_score = score.award_point(winner, 1)
    assert new_score.game_status == expected_status

@pytest.mark.parametrize(
        "points_p1,points_p2,winner,expected_p1,expected_p2",
        [
            (0, 0, 1, 1, 0),
            (5, 3, 1, 6, 3),
            (6, 5, 1, 0, 0),   # 7:5 -> победа (очки сбрасываются)
            (6, 6, 1, 7, 6),   # 7:6 -> ещё не победа
            (7, 7, 1, 8, 7),   # 8:7 -> ещё не победа
            (8, 7, 1, 0, 0),   # 9:7 -> победа (очки сбрасываются)
        ],)
def test_tiebreak_scenarios(points_p1, points_p2, winner, expected_p1, expected_p2):
    score = Score(
            games_p1=6, games_p2=6,
            points_p1=points_p1, points_p2=points_p2,
            game_status=GameStatus.TIEBREAK,
        )
    new_score = score.award_point(winner, 1)
    assert new_score.points_p1 == expected_p1
    assert new_score.points_p2 == expected_p2

@pytest.mark.parametrize(
        "sets_p1,sets_p2,games_p1,games_p2,points_p1,points_p2,winner,expected_status",
        [
            (0, 0, 5, 4, 3, 1, 1, MatchStatus.ONGOING),   # 1:0 по сетам
            (0, 1, 5, 4, 3, 1, 1, MatchStatus.ONGOING),   # 1:1 по сетам
            (1, 1, 5, 4, 3, 1, 1, MatchStatus.FINISHED),  # 2:1 -> победа
            (1, 0, 4, 5, 2, 3, 2, MatchStatus.ONGOING),   # 1:1 по сетам
        ],
    )
def test_match_status_transitions(sets_p1, sets_p2, games_p1, games_p2, points_p1, points_p2, winner, expected_status):
    score = Score(sets_p1=sets_p1, sets_p2=sets_p2, games_p1=games_p1, games_p2=games_p2, points_p1=points_p1, points_p2=points_p2)
    new_score = score.award_point(winner, 1)
    assert new_score.match_status == expected_status