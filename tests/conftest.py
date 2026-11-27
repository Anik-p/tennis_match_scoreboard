import socket
import threading
import time
from http.client import HTTPConnection
from urllib.parse import parse_qs, urlencode, urlparse

import pytest

from tennis_scoreboard.application.match_service import MatchService
from tennis_scoreboard.domain.enums.match_status import MatchStatus
from tennis_scoreboard.domain.match.entity import Match
from tennis_scoreboard.domain.match.score import Score
from tennis_scoreboard.domain.player.entity import Player
from tennis_scoreboard.main import app_start


class InMemoryPlayerRepo:
    def __init__(self):
        self._players: dict[int, Player] = {}
        self._next_id = 1

    def get_by_name(self, name: str) -> Player | None:
        for player in self._players.values():
            if player.name == name:
                return player
        return None

    def get_by_id(self, player_id: int) -> Player | None:
        return self._players.get(player_id)

    def get_by_ids(self, player_ids: list[int]) -> list[Player]:
        return [self._players[pid] for pid in player_ids if pid in self._players]

    def create_player(self, player: Player) -> None:
        player.id = self._next_id
        self._next_id += 1
        self._players[player.id] = player


class InMemoryMatchRepo:
    def __init__(self):
        self._matches: dict[str, Match] = {}

    def add(self, match: Match) -> None:
        self._matches[match.uuid] = match

    def get_match_by_uuid(self, uuid: str) -> Match | None:
        return self._matches.get(uuid)

    def get_finished(
        self,
        player_name: str | None,
        page: int,
        per_page: int,
    ) -> tuple[list[Match], int]:

        finished = [
            m for m in self._matches.values() if m.status == MatchStatus.FINISHED
        ]

        if player_name:
            pass

        total = len(finished)
        start = (page - 1) * per_page
        end = start + per_page
        return finished[start:end], total


class InMemoryUoW:
    def __init__(self):
        self.player_repo = InMemoryPlayerRepo()
        self.match_repo = InMemoryMatchRepo()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def flush(self) -> None:
        pass


def http_request(host: str, port: int, method: str, path: str, body=None, headers=None):
    conn = HTTPConnection(host, port, timeout=5.0)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        data = response.read()
        return response.status, dict(response.getheaders()), data
    finally:
        conn.close()


@pytest.fixture(scope="module")
def match_uuid(server):
    host, port = server
    data = urlencode({"player1_name": "Roger Federer", "player2_name": "Rafael Nadal"})
    status, headers, body = http_request(
        host,
        port,
        "POST",
        "/new-match",
        body=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert status == 303
    location = headers["Location"]
    return parse_qs(urlparse(location).query)["uuid"][0]


@pytest.fixture(scope="module")
def server():
    host, port = "127.0.0.1", 8000
    errors: list[BaseException] = []

    def run():
        try:
            app_start()
        except BaseException as exc:
            errors.append(exc)

    thread = threading.Thread(target=run, daemon=True)
    thread.start()

    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        if errors:
            raise RuntimeError("Server crashed on startup") from errors[0]
        if not thread.is_alive():
            raise RuntimeError("Server thread exited without opening the port")
        try:
            with socket.create_connection((host, port), timeout=0.2):
                break
        except OSError:
            time.sleep(0.05)
    else:
        raise TimeoutError(f"Server {host}:{port} did not start within 5 s")

    yield host, port


@pytest.fixture
def uow():
    return InMemoryUoW()


@pytest.fixture
def match_service():
    return MatchService()


@pytest.fixture
def sample_score():
    return Score()


@pytest.fixture
def sample_match():
    return Match.create(player1_id=1, player2_id=2)
