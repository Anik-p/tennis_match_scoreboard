from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from tennis_scoreboard.domain.exceptions import AppError, InvalidScoreTransitionError
from tennis_scoreboard.web.response import Response

if TYPE_CHECKING:
    from jinja2 import Environment

    from tennis_scoreboard.application.interfaces.service import MatchServiceProtocol
    from tennis_scoreboard.application.interfaces.uow import AbstractUnitOfWork
    from tennis_scoreboard.application.validators.validator import InputValidator


class MatchController:
    def __init__(
        self,
        session_factory: Callable[[], AbstractUnitOfWork],
        match_service: MatchServiceProtocol,
        validator: InputValidator,
        template_env: Environment,
    ):

        self._uow_factory = session_factory
        self._match_service = match_service
        self._validator = validator
        self._template_env = template_env

    def _render(self, template: str, **kwargs) -> str:
        return self._template_env.get_template(template).render(**kwargs)

    def index(self, params: dict[str, str]) -> Response:
        return Response.html(self._render("index.html"))

    def new_match_form(self, params: dict) -> Response:
        return Response.html(self._render("new-match.html", error=None))

    def create_new_match(self, params: dict[str, str]) -> Response:
        name_p1 = params.get("player1_name", "").strip()
        name_p2 = params.get("player2_name", "").strip()
        try:
            self._validator.validate_name_players(name_p1, name_p2)
        except AppError as err:
            return Response.html(
                self._render("new-match.html", error=str(err)), status=err.status_code
            )
        with self._uow_factory() as uow:
            view = self._match_service.new_match(uow, name_p1, name_p2)
        return Response.redirect(f"/match-score?uuid={view.uuid}")

    def get_match_score(self, params: dict[str, str]) -> Response:
        with self._uow_factory() as uow:
            view = self._match_service.get_match(uow, params.get("uuid"))
        return Response.html(self._render("match-score.html", match=view))

    def award_point(self, params: dict[str, str]) -> Response:
        with self._uow_factory() as uow:
            try:
                int(params.get("winner_id"))
            except ValueError:
                raise InvalidScoreTransitionError("no winner id") from None

            view = self._match_service.award_point(
                uow, params.get("uuid"), int(params.get("winner_id"))
            )
        return Response.redirect(f"/match-score?uuid={view.uuid}")

    def get_matches(self, params: dict[str, str]) -> Response:
        page = self._to_page(params.get("page"))
        player_name = params.get("filter_by_player_name", "").strip() or None
        with self._uow_factory() as uow:
            dto = self._match_service.get_finished_matches(uow, page, player_name)
        return Response.html(
            self._render(
                "matches.html",
                matches=dto.matches,
                page=page,
                pages=dto.pages,
                total=dto.total,
                filter=player_name or "",
            )
        )

    @staticmethod
    def _to_page(raw: str | None) -> int:
        try:
            return max(1, int(raw)) if raw else 1
        except ValueError:
            return 1
