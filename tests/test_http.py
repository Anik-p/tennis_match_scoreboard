import pytest
import re
from http.client import HTTPConnection
from urllib.parse import urlencode
import threading
import time
from main import app_start 

TEST_UUID = ""

@pytest.fixture(scope="module")
def server():
    server_thread = threading.Thread(target=app_start, daemon=True)
    server_thread.start()
    time.sleep(1.5)
    yield HTTPConnection("127.0.0.1", 8000)

def test_index_page_renders(server):
    server.request("GET", "/")
    response = server.getresponse()
    assert response.status == 200
    body = response.read().decode("utf-8")
    assert "Welcome to Tennis Scoreboard" in body
    assert 'href="/new-match"' in body
    assert 'href="/matches"' in body

def test_new_match_form_renders(server):
    server.request("GET", "/new-match")
    response = server.getresponse()
    assert response.status == 200
    body = response.read().decode("utf-8") 
    assert "Start new match" in body
    assert 'name="player1_name"' in body
    assert 'name="player2_name"' in body

def test_create_match_success_redirect(server):
    data = urlencode({
            "player1_name": "Roger Federer",
            "player2_name": "Rafael Nadal",
        })
    server.request(
            "POST",
            "/new-match",
            body=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
    response = server.getresponse()
    assert response.status == 302
    location = response.getheader("Location")
    assert location is not None
    assert "/match-score?uuid=" in location
    global TEST_UUID
    TEST_UUID = location.split("uuid=")[1]

def test_match_score_page_renders(server):
    if not TEST_UUID:
        test_create_match_success_redirect(server)
    server.request("GET", f"/match-score?uuid={TEST_UUID}")
    response = server.getresponse()
    assert response.status == 200
    body = response.read().decode("utf-8")
    assert "Roger Federer" in body
    assert "Rafael Nadal" in body
    assert re.search(r'name="winner_id"\s+value="\d+"', body) is not None
    assert 'class="score-btn"' in body

def test_award_point_and_redirect(server):
    if not TEST_UUID:
        test_create_match_success_redirect(server)
    server.request("GET", f"/match-score?uuid={TEST_UUID}")
    response = server.getresponse()
    body = response.read().decode("utf-8")
    match = re.search(r'name="winner_id"\s+value="(\d+)"', body)
    assert match is not None, "Не найден hidden input с winner_id"
    player1_id = match.group(1)
        
    data = urlencode({"winner_id": player1_id})
    server.request(
            "POST",
            f"/match-score?uuid={TEST_UUID}",
            body=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
    response = server.getresponse()
    assert response.status == 302
    location = response.getheader("Location")
    assert f"/match-score?uuid={TEST_UUID}" in location

def test_matches_list_with_filter(server):
    server.request("GET", "/matches?filter_by_player_name=Federer")
    response = server.getresponse()
    assert response.status == 200
    body = response.read().decode("utf-8")
    assert 'name="filter_by_player_name"\n'
    '                  value="Federer"' in body.replace(" ", "").replace("\n", "") or "Federer" in body
    assert "Player One" in body
    assert "Player Two" in body
    assert "Winner" in body

def test_match_not_found_404(server):
    server.request("GET", "/match-score?uuid=00000000-0000-0000-0000-000000000000")
    response = server.getresponse()
    assert response.status == 404