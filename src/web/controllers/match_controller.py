from domain.exceptions.base import AppError
from web.response import Response
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from sqlalchemy.orm import Session
    from domain.match.service import MatchService
    from application.validators.validator import InputValidator
    from jinja2 import Environment

class MatchController:
    def __init__( self,
                  session_fabric: Callable[[], Session],
                  match_service: MatchService,
                  validator: InputValidator,
                  template_env: Environment):
        
        self._session_fabric = session_fabric
        self._match_service = match_service
        self._validator = validator
        self._template_env = template_env

    def _render(self, template: str, **kwargs) -> str:
        """
        Метод для рендера страниц HTML

        Компоненты:
            - template - принимает имя файла шаблона, который нужно отрисовать (например, "match-score.html" или "matches.html").
            - **kwargs - именованные аргументы для Jinja2
            - self._template_env.get_template(template) - обращается к объекту Environment библиотеки Jinja2
                Jinja2 идет в папку, считывает его и компилирует в специальный внутренний объект шаблона Python
            - .render - метод запускает движок шаблонизатора: он сканирует HTML-файл,
                 находит конструкции вида {{ player1.Name }} или {% for match in matches %},
                 вырезает и подставляет вместо него текстовые значения или генерирует циклы
        - На выходе получается чистый HTML-текст
        """
        return self._template_env.get_template(template).render(**kwargs)

    def index(self, params: dict[str, str]) -> Response:
        return Response().html(self._render("index.html"))

    def new_match_form(self, params: dict) -> Response:
        return Response().html(self._render("new-match.html", error=None))
        
    def create_new_match(self, params: dict[str, str]) -> Response:
        name_p1 = params.get("player1_name", "").strip()
        name_p2 = params.get("player2_name", "").strip()
        try:
            self._validator.validate_name_players(name_p1, name_p2)
        except AppError as err:
            return Response().html(self._render("new-match.html", error=str(err)), status=err.status_code)
        with self._session_fabric as uow:
            view = self._match_service.new_match(uow, name_p1, name_p2)
        return Response().redirect(f"/match-score?uuid={view.uuid}")

    def get_match_score(self, params: dict[str, str]) -> Response:
        with self._session_fabric as uow:
            view = self._match_service.get_match(uow, params.get("uuid"))
        return Response().html(self._render("match-score.html", match=view))

    def award_point(self, params: dict[str, str]) -> Response:
        with self._session_fabric as uow:
            view = self._match_service.award_point(uow, params.get("uuid"), params.get("winner_id"))
        return Response().redirect(f"/match-score?uuid={view.uuid}")

    def get_matches(self, params: dict[str, str]) -> Response:
        page = self._to_page(params.get("page"))
        player_name = params.get("filter_by_player_name", "").strip() or None
        with self._session_fabric as uow:
            dto = self._match_service.get_finished_matches(uow, page, player_name)
        return Response().html(self._render("matches.html",
                                 matches=dto.matchs,
                                 page=page,
                                 pages=dto.page,
                                 total=dto.total,
                                 filter=player_name or ""))

    @staticmethod
    def _to_page(raw: str | None) -> int:
        try:
            return max(1, int(raw)) if raw else 1
        except ValueError:
            return 1