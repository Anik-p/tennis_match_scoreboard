from web.server import Application
from domain.match.service import MatchService
from domain.enums.match_status import MatchStatus
from infrastructure.uow.sqlalchemy_uow import SQLAlchemyUnitOfWork
from infrastructure.db.engine import SessionLocal
from infrastructure.repositories.match_repository import MatchRepository
from infrastructure.repositories.player_repository import PlayerRepository
from web.controllers.match_controller import MatchController
from application.validators.validator import InputValidator
from jinja2 import Environment, FileSystemLoader, select_autoescape
from infrastructure.db.engine import init_db
from pathlib import Path

def _templates_dir():
    return Path(__file__).parent.parent.parent.resolve() / "frontend" / "templates"

def _static_dir():
    return Path(__file__).parent.parent.parent.resolve() / "frontend" / "static"

def create_app():
    template_env: Environment = Environment(loader=FileSystemLoader(_templates_dir()),
                                       autoescape=select_autoescape(["html"]))
    template_env.globals["MatchStatus"] = MatchStatus
    static_dir = _static_dir()
    init_db()
    validator = InputValidator()
    match_service = MatchService()

    session_fabric = SQLAlchemyUnitOfWork(SessionLocal, PlayerRepository, MatchRepository)
    controller_match = MatchController(session_fabric, match_service, validator, template_env)
    app = Application(controller_match, template_env, static_dir)
    return app