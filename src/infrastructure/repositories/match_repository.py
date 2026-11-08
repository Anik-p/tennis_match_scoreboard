import json
from sqlalchemy import select, func, or_
from sqlalchemy.orm import aliased
from domain.match.entity import Match
from domain.match.score import Score
from infrastructure.db.models.match import MatchModel
from infrastructure.db.models.player import PlayerModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

class MatchRepository:
    def __init__(self, session: "Session"):
        self._session = session

    def add(self, match_: Match) -> None:
        """
        INSERT INTO Match
        VALUES (UUID,Player1,Player2,Winner,score)
        """
        existing = self._session.execute(
            select(MatchModel).where(MatchModel.UUID == match_.uuid)
        ).scalar_one_or_none()
        
        if existing:
            self._update_model(existing, match_)
        else:
            new_model = self._to_model(match_)
            self._session.add(new_model)

    def get_match_by_uuid(self, uuid: str) -> Match | None:
        """
        SELECT * FROM Match
        WHERE UUID = uuid
        LIMIT 1
        """
        model = self._session.execute(
            select(MatchModel).where(MatchModel.UUID == uuid)
        ).scalar_one_or_none()
        return self._to_domain(model) if model else None

    def get_all(self) -> list[Match]:
        """
            SELECT * FROM Match
        """
        return self._to_domain(self._session.execute(select(MatchModel)).scalars().all())


    def get_finished(self,
                     player_name: str | None, page: int,
                     per_page: int) -> tuple[list[Match], int]:
        """
        stmt:

            SELECT * FROM Match 
            JOIN Player as p1 ON Match.Player1 = Player.ID
            JOIN Player as p2 ON Match.Player2 = Player.ID
            WHERE Match.Winner IS NOT None AND
            (p1.Name LIKE %player_name% OR
            p2.Name LIKE %player_name%);

        total:

            SELECT COUNT(*) FROM (stmt)

        rows:

            SELECT * FROM stmt
            ORDER BY Maych.ID desc
            LIMIT per_page OFFSET (page - 1) * per_page 
        """
        
        p1_player = aliased(PlayerModel)
        p2_player = aliased(PlayerModel)

        stmt = (
            select(MatchModel)
            .join(p1_player, MatchModel.Player1 == p1_player.ID)
            .join(p2_player, MatchModel.Player2 == p2_player.ID)
            .where(MatchModel.Winner.isnot(None))
        )
        
        if player_name:
            like_f = f"%{player_name}%"
            stmt = stmt.where(or_(p1_player.Name.like(like_f), p2_player.Name.like(like_f)))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self._session.scalar(count_stmt) or 0
        
        rows = self._session.scalars(
            stmt.order_by(MatchModel.ID.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        ).all()
        
        return [self._to_domain(model) for model in rows], total

    def flush(self) -> None:
        """
        Отправляет изменения в базу данных без их окончательной фиксации, то есть без выполнения коммита.
        Это полезно, когда нужно сгенерировать данные, такие как идентификаторы (например, user.id),
        чтобы использовать их до фактического сохранения данных в базе.
        При этом сама транзакция остаётся открытой, и окончательное сохранение происходит позже, при вызове commit
        """
        self._session.flush()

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