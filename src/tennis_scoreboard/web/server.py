import logging

logger = logging.getLogger(__name__)

from http.server import ThreadingHTTPServer

from tennis_scoreboard.web.controllers.match_controller import MatchController
from tennis_scoreboard.web.handler import Handler
from tennis_scoreboard.web.router import Router


class Application:
    def __init__(self, controllers: MatchController, env, static_dir):
        self.controllers = controllers
        self.env = env
        self.static_dir = static_dir
        self.router = Router()
        self._register_routes()

    def _register_routes(self) -> None:
        self.router.register("GET", "/", self.controllers.index)
        self.router.register("GET", "/new-match", self.controllers.new_match_form)
        self.router.register("POST", "/new-match", self.controllers.create_new_match)
        self.router.register("GET", "/match-score", self.controllers.get_match_score)
        self.router.register("POST", "/match-score", self.controllers.award_point)
        self.router.register("GET", "/matches", self.controllers.get_matches)

    def create_request_handler(self, request, client_address, server):
        return Handler(
            request=request,
            client_address=client_address,
            server=server,
            router=self.router,
            static_dir=self.static_dir,
            env=self.env,
        )

    def run(self, host: str, port: int):
        server = ThreadingHTTPServer((host, port), self.create_request_handler)
        logger.info(f"Сервер запущен на {host}:{port}")
        server.serve_forever()
