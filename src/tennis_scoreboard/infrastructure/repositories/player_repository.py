from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import select

from tennis_scoreboard.domain.player.entity import Player
from tennis_scoreboard.infrastructure.db.models.player import PlayerModel
from tennis_scoreboard.infrastructure.repositories.error_decorator import db_errors

if TYPE_CHECKING:
    from sqlalchemy.orm import Session


class PlayerRepository:
    def __init__(self, session: Session):
        self._session = session

    def create_player(self, player: Player) -> None:
        with db_errors("create_player"):
            new_model = self._to_model(player)
            self._session.add(new_model)
            self._session.flush()
            player.id = new_model.ID

    def get_by_ids(self, pl_ids: list[int]) -> list[Player]:
        with db_errors("get_by_ids"):
            if not pl_ids:
                return []
            result = (
                self._session.execute(
                    select(PlayerModel).where(PlayerModel.ID.in_(pl_ids))
                )
                .scalars()
                .all()
            )
            return [self._to_domain(pl) for pl in result]

    def get_by_name(self, name: str) -> Player | None:
        with db_errors("get_by_name"):
            model = self._session.execute(
                select(PlayerModel).where(PlayerModel.Name == name)
            ).scalar_one_or_none()
            return self._to_domain(model)

    def _to_domain(self, model: PlayerModel | None) -> Player | None:
        if not model:
            return None
        return Player(id=model.ID, name=model.Name)

    def _to_model(self, player: Player) -> PlayerModel:
        return PlayerModel(Name=player.name)
