from __future__ import annotations

import json
from typing import TYPE_CHECKING

from sqlalchemy import func, or_, select
from sqlalchemy.orm import aliased

from tennis_scoreboard.domain.match.entity import Match
from tennis_scoreboard.domain.match.score import Score
from tennis_scoreboard.infrastructure.db.models.match import MatchModel
from tennis_scoreboard.infrastructure.db.models.player import PlayerModel
from tennis_scoreboard.infrastructure.repositories.error_decorator import db_errors

if TYPE_CHECKING:
    from sqlalchemy.orm import Session


class MatchRepository:
    def __init__(self, session: Session):
        self._session = session

    def add(self, match_: Match) -> None:
        with db_errors("add"):
            existing = self._session.execute(
                select(MatchModel).where(MatchModel.UUID == match_.uuid)
            ).scalar_one_or_none()

            if existing:
                self._update_model(existing, match_)
            else:
                new_model = self._to_model(match_)
                self._session.add(new_model)

    def get_match_by_uuid(self, uuid: str) -> Match | None:
        with db_errors("get_match_by_uuid"):
            model = self._session.execute(
                select(MatchModel).where(MatchModel.UUID == uuid)
            ).scalar_one_or_none()
            return self._to_domain(model) if model else None

    def get_finished(
        self, player_name: str | None, page: int, per_page: int
    ) -> tuple[list[Match], int]:
        with db_errors("get_finished"):
            p1_player = aliased(PlayerModel)
            p2_player = aliased(PlayerModel)

            stmt = (
                select(MatchModel.Player1, MatchModel.Player2, MatchModel.Winner)
                .join(p1_player, MatchModel.Player1 == p1_player.ID)
                .join(p2_player, MatchModel.Player2 == p2_player.ID)
                .where(MatchModel.Winner.isnot(None))
            )

            if player_name:
                escaped = self._escape_like(player_name)
                like_f = f"%{escaped}%"
                stmt = stmt.where(
                    or_(
                        p1_player.Name.like(like_f, escape="\\"),
                        p2_player.Name.like(like_f, escape="\\"),
                    )
                )

            count_stmt = select(func.count()).select_from(stmt.subquery())
            total = self._session.scalar(count_stmt) or 0

            rows = self._session.execute(
                stmt.order_by(MatchModel.ID.desc())
                .offset((page - 1) * per_page)
                .limit(per_page)
            ).all()
            return [self._row_to_match(row) for row in rows], total

    def _escape_like(self, value: str) -> str:
        return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

    def _row_to_match(self, row: tuple) -> Match:
        player1_id, player2_id, winner_id = row
        return Match(
            player1_id=player1_id,
            player2_id=player2_id,
            winner_id=winner_id,
        )

    def _to_domain(self, model: MatchModel) -> Match:
        score_dict = json.loads(model.score_json)
        score = Score.from_dict(score_dict)

        return Match(
            id=model.ID,
            uuid=model.UUID,
            player1_id=model.Player1,
            player2_id=model.Player2,
            score=score,
            status=score.match_status,
            winner_id=model.Winner,
        )

    def _to_model(self, match_: Match) -> MatchModel:
        return MatchModel(
            UUID=match_.uuid,
            Player1=match_.player1_id,
            Player2=match_.player2_id,
            Winner=match_.winner_id,
            score_json=json.dumps(match_.score.to_dict(), ensure_ascii=False),
        )

    def _update_model(self, model: MatchModel, match_: Match) -> None:
        model.Player1 = match_.player1_id
        model.Player2 = match_.player2_id
        model.Winner = match_.winner_id
        model.score_json = json.dumps(match_.score.to_dict(), ensure_ascii=False)
