import logging

from tennis_scoreboard.config import load_settings
from tennis_scoreboard.infrastructure.db.engine import (
    create_db_engine,
    create_session_factory,
)
from tennis_scoreboard.web.bootstrap import create_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)


def app_start():
    setting = load_settings()
    engine = create_db_engine(setting)
    session_factory = create_session_factory(engine)
    app = create_app(session_factory)
    try:
        logger.info("Starting server...")
        app.run(setting.api_host, setting.api_port)
    except KeyboardInterrupt:
        logger.info("Server stopped by user...")
    except SystemExit:
        logger.info("Program is shutting down...")
    except Exception:
        logger.exception("An unexpected error occurred")
    finally:
        logger.info("Closing connection")
        engine.dispose()


if __name__ == "__main__":
    app_start()
