from __future__ import annotations

import logging

logger = logging.getLogger(__name__)
import mimetypes
import shutil
from email.utils import formatdate, parsedate_to_datetime
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, unquote, urlparse

from jinja2 import Environment

from tennis_scoreboard.domain.exceptions import AppError, InfrastructureError
from tennis_scoreboard.web.response import Response

if TYPE_CHECKING:
    from tennis_scoreboard.web.router import Router


class Handler(BaseHTTPRequestHandler):
    MAX_BODY_SIZE = 64 * 1024
    STATIC_PREFIXES = ("/css/", "/js/", "/images/")

    def __init__(
        self,
        request,
        client_address,
        server,
        router: Router,
        static_dir: Path,
        env: Environment,
    ):

        self._static_dir = static_dir
        self._env = env
        self._router = router
        super().__init__(request, client_address, server)

    def do_GET(self):
        return self._dispatch("GET")

    def do_POST(self):
        return self._dispatch("POST")

    def _dispatch(self, method: str):
        try:
            parsed = urlparse(self.path)
            url_path = unquote(parsed.path)
            if url_path.startswith(self.STATIC_PREFIXES):
                return self._serve_static(url_path, parsed.query)
            query_params = parse_qs(parsed.query)
            handler = self._router.resolve(parsed.path, method=method)
            params = {key: value[0] for key, value in query_params.items()}
            if method == "POST":
                params.update(self.get_params())
            response = handler(params)
        except AppError as err:
            response = self._error_response(err.status_code, str(err))
        except Exception:
            logger.exception("Необработанная ошибка: %s %s", method, self.path)
            response = self._error_response(500, "Внутренняя ошибка сервера")
        self._send_response(response)

    def _error_response(self, status: int, message: str) -> Response:
        try:
            html = self._env.get_template("error.html").render(
                status=status, message=message
            )
        except Exception:
            logger.exception("error.html render failed")
            html = f"<h1>Ошибка {status}</h1><p>{message}</p>"
        return Response.html(html, status)

    def _serve_static(self, url_path: str, query: str) -> None:
        root = self._static_dir.resolve()
        relative = url_path.lstrip("/")
        file_path = (root / relative).resolve()

        if not file_path.is_relative_to(root):
            self._error_response(403, "Доступ запрещён")
            return
        if not file_path.is_file():
            self._error_response(404, "Файл не найден")
            return

        versioned = "v" in parse_qs(query)
        self._serve_file(file_path, versioned=versioned)

    def _serve_file(self, file_path: Path, *, versioned: bool) -> None:
        stat = file_path.stat()
        etag = f'"{stat.st_mtime_ns:x}-{stat.st_size:x}"'
        last_modified = formatdate(stat.st_mtime, usegmt=True)
        cache_control = (
            "public, max-age=31536000, immutable"
            if versioned
            else "public, max-age=86400"
        )

        def not_modified() -> None:
            self.send_response(304)
            self.send_header("Cache-Control", cache_control)
            self.send_header("ETag", etag)
            self.send_header("Last-Modified", last_modified)
            self.end_headers()

        inm = self.headers.get("If-None-Match", "")
        if inm == "*" or etag in [t.strip() for t in inm.split(",")]:
            return not_modified()

        ims = self.headers.get("If-Modified-Since")
        if ims:
            try:
                if parsedate_to_datetime(ims).timestamp() >= int(stat.st_mtime):
                    return not_modified()
            except (TypeError, ValueError):
                pass

        mime = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(stat.st_size))
        self.send_header("Cache-Control", cache_control)
        self.send_header("ETag", etag)
        self.send_header("Last-Modified", last_modified)
        self.end_headers()

        with file_path.open("rb") as f:
            shutil.copyfileobj(f, self.wfile)

    def get_params(self) -> dict[str, str]:
        raw = self.headers.get("Content-Length")
        if raw is None:
            raise InfrastructureError("Отсутствует Content-Length")
        try:
            length = int(raw)
        except ValueError:
            raise InfrastructureError("Некорректный Content-Length")
        if length < 0 or length > self.MAX_BODY_SIZE:
            raise InfrastructureError("Слишком большое тело запроса")

        body = self.rfile.read(length).decode("utf-8")
        params = parse_qs(body, keep_blank_values=True)
        return {k: v[0] for k, v in params.items()}

    def _send_response(self, response: Response) -> None:
        self.send_response(response.status)
        for key, value in (response.headers or {}).items():
            self.send_header(key, value)

        if response.headers:
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        data = response.body
        if not isinstance(data, bytes):
            data = str(data).encode("utf-8")
        self.send_response(response.status)
        self.send_header("Content-Type", response.content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:
        self.send_response(200)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header(
            "Access-Control-Allow-Headers", "Content-Type, X-Requested-With"
        )
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()
