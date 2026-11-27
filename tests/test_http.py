import re
from urllib.parse import urlencode

import pytest

from .conftest import http_request

pytestmark = pytest.mark.integration


def test_index_page_renders(server):
    host, port = server
    status, _, body = http_request(host, port, "GET", "/")
    assert status == 200
    text = body.decode("utf-8")
    assert "Welcome to Tennis Scoreboard" in text
    assert 'href="/new-match"' in text
    assert 'href="/matches"' in text


def test_new_match_form_renders(server):
    host, port = server
    data = urlencode({"player1_name": "Roger Federer", "player2_name": "Rafael Nadal"})
    status, headers, _ = http_request(
        host,
        port,
        "POST",
        "/new-match",
        body=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert status == 303
    location = headers.get("Location")
    assert location and "/match-score?uuid=" in location


def test_create_match_success_redirect(server):
    host, port = server
    data = urlencode({"player1_name": "Roger Federer", "player2_name": "Rafael Nadal"})
    status, headers, _ = http_request(
        host,
        port,
        "POST",
        "/new-match",
        body=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert status == 303
    location = headers.get("Location")
    assert location and "/match-score?uuid=" in location


def test_match_score_page_renders(server, match_uuid):
    host, port = server
    status, _, body = http_request(host, port, "GET", f"/match-score?uuid={match_uuid}")
    assert status == 200
    text = body.decode("utf-8")
    assert "Roger Federer" in text


def test_award_point_and_redirect(server, match_uuid):
    host, port = server
    _, _, body = http_request(host, port, "GET", f"/match-score?uuid={match_uuid}")
    text = body.decode("utf-8")

    match = re.search(r'name="winner_id"\s+value="(\d+)"', text)
    assert match is not None
    player1_id = match.group(1)

    data = urlencode({"winner_id": player1_id})
    status, headers, _ = http_request(
        host,
        port,
        "POST",
        f"/match-score?uuid={match_uuid}",
        body=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert status == 303
    assert f"/match-score?uuid={match_uuid}" in headers["Location"]


def test_match_not_found_404(server):
    host, port = server
    status, _, _ = http_request(
        host, port, "GET", "/match-score?uuid=00000000-0000-0000-0000-000000000000"
    )
    assert status == 404
