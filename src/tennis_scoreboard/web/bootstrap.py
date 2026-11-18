from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from tennis_scoreboard.application.interfaces.uow import AbstractUnitOfWork
from tennis_scoreboard.application.match_service import MatchService
from tennis_scoreboard.application.validators.validator import InputValidator
from tennis_scoreboard.domain.enums.match_status import MatchStatus
from tennis_scoreboard.infrastructure.db.engine import sessionmaker
from tennis_scoreboard.infrastructure.repositories.match_repository import (
    MatchRepository,
)
from tennis_scoreboard.infrastructure.repositories.player_repository import (
    PlayerRepository,
)
from tennis_scoreboard.infrastructure.uow.sqlalchemy_uow import SQLAlchemyUnitOfWork
from tennis_scoreboard.web.assets import StaticAssets
from tennis_scoreboard.web.controllers.match_controller import MatchController
from tennis_scoreboard.web.server import Application

TEMPLATES_DIR = Path(__file__).parent.resolve() / "templates"
STATIC_DIR = Path(__file__).parent.resolve() / "static"


def create_app(session_factory: sessionmaker):
    env: Environment = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(["html"]),
    )
    assets = StaticAssets(STATIC_DIR)
    env.globals["static_url"] = assets.url
    env.globals["MatchStatus"] = MatchStatus
    validator = InputValidator()
    match_service = MatchService()
    session_fabric = _create_session(session_factory)
    controller_match = MatchController(session_fabric, match_service, validator, env)
    app = Application(controller_match, env, STATIC_DIR)
    return app


def _create_session(session_factory: sessionmaker) -> AbstractUnitOfWork:
    return SQLAlchemyUnitOfWork(
        session_factory,
        PlayerRepository,
        MatchRepository,
    )
