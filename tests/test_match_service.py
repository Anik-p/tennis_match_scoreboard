import pytest

from tennis_scoreboard.domain.enums.match_status import MatchStatus
from tennis_scoreboard.domain.exceptions import MatchNotFoundError


def test_create_new_match(uow, match_service):
    dto = match_service.new_match(uow, "Player 1", "Player 2")
    assert dto.uuid != ""
    assert dto.player1 == "Player 1"
    assert dto.player2 == "Player 2"
    assert dto.match_status == MatchStatus.ONGOING


def test_create_match_creates_players(uow, match_service):
    match_service.new_match(uow, "New Player 1", "New Player 2")
    assert uow.player_repo.get_by_name("New Player 1") is not None
    assert uow.player_repo.get_by_name("New Player 2") is not None


def test_create_match_reuses_existing_players(uow, match_service):
    match_service.new_match(uow, "Existing Player", "Player 2")
    match_service.new_match(uow, "Existing Player", "Player 3")
    players = [
        p for p in uow.player_repo._players.values() if p.name == "Existing Player"
    ]
    assert len(players) == 1


@pytest.mark.parametrize(
    "name_p1,name_p2",
    [
        ("Alice", "Bob"),
        ("Nadal", "Djokovic"),
        ("Player One", "Player Two"),
    ],
)
def test_create_match_with_different_names(uow, match_service, name_p1, name_p2):
    dto = match_service.new_match(uow, name_p1, name_p2)
    assert dto.player1 == name_p1
    assert dto.player2 == name_p2


def test_get_match(uow, match_service):
    created = match_service.new_match(uow, "Player 1", "Player 2")
    retrieved = match_service.get_match(uow, created.uuid)
    assert retrieved.uuid == created.uuid


def test_get_match_not_found(uow, match_service):
    with pytest.raises(MatchNotFoundError):
        match_service.get_match(uow, "non-existent-uuid")


@pytest.mark.parametrize(
    "invalid_uuid",
    [
        "",
        "non-existent",
        "12345",
    ],
)
def test_get_match_with_invalid_uuid(uow, match_service, invalid_uuid):
    with pytest.raises(MatchNotFoundError):
        match_service.get_match(uow, invalid_uuid)


@pytest.mark.parametrize(
    "winner_name,expected_p1,expected_p2",
    [
        ("Player 1", "15", "0"),
        ("Player 2", "0", "15"),
    ],
)
def test_award_first_point(uow, match_service, winner_name, expected_p1, expected_p2):
    dto = match_service.new_match(uow, "Player 1", "Player 2")
    winner = uow.player_repo.get_by_name(winner_name)
    updated = match_service.award_point(uow, dto.uuid, int(winner.id))
    assert updated.points[0] == expected_p1
    assert updated.points[1] == expected_p2


def test_award_multiple_points(uow, match_service):
    dto = match_service.new_match(uow, "Player 1", "Player 2")
    player1 = uow.player_repo.get_by_name("Player 1")
    for _ in range(4):
        dto = match_service.award_point(uow, dto.uuid, int(player1.id))
    assert dto.games[0] == 1
    assert dto.games[1] == 0


@pytest.mark.parametrize(
    "points_to_win,expected_games_p1,expected_games_p2",
    [
        (4, 1, 0),  # 4 points = 1 game
        (8, 2, 0),  # 8 points = 2 games
        (12, 3, 0),  # 12 points = 3 games
    ],
)
def test_win_multiple_games(
    uow, match_service, points_to_win, expected_games_p1, expected_games_p2
):
    dto = match_service.new_match(uow, "Player 1", "Player 2")
    player1 = uow.player_repo.get_by_name("Player 1")
    for _ in range(points_to_win):
        dto = match_service.award_point(uow, dto.uuid, int(player1.id))
    assert dto.games[0] == expected_games_p1
    assert dto.games[1] == expected_games_p2


def test_full_match_flow(uow, match_service):
    dto = match_service.new_match(uow, "Player 1", "Player 2")
    player1 = uow.player_repo.get_by_name("Player 1")
    # To win: 4 points * 6 games * 2 sets = 48 points
    for _ in range(48):
        dto = match_service.award_point(uow, dto.uuid, int(player1.id))
    assert dto.match_status == MatchStatus.FINISHED
    assert dto.winner is not None


def test_get_finished_matches(uow, match_service):
    dto = match_service.new_match(uow, "Player 1", "Player 2")
    player1 = uow.player_repo.get_by_name("Player 1")
    for _ in range(48):
        dto = match_service.award_point(uow, dto.uuid, int(player1.id))
    view = match_service.get_finished_matches(uow, pages=1, player_name=None)
    assert view.total == 1
    assert len(view.matches) == 1


@pytest.mark.parametrize(
    "pages,expected_count",
    [
        (1, 5),  # first page, maximum 5 matches
        (2, 0),  # second page - empty
    ],
)
def test_finished_matches_pagination(uow, match_service, pages, expected_count):
    for i in range(5):
        dto = match_service.new_match(uow, f"P{i}1", f"P{i}2")
        player1 = uow.player_repo.get_by_name(f"P{i}1")
        for _ in range(48):
            dto = match_service.award_point(uow, dto.uuid, int(player1.id))
    view = match_service.get_finished_matches(uow, pages=pages, player_name=None)
    assert len(view.matches) == expected_count
