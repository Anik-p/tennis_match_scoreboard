from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Response:
    body: str | bytes = ""
    status: int = 200
    content_type: str = "text/html; charset=utf-8"
    headers: dict = field(default_factory=dict)

    @classmethod
    def html(cls, html: str, status: int = 200) -> Response:
        return cls(body=html.encode("utf-8"), status=status)

    @classmethod
    def redirect(cls, location: str, status: int = 303) -> Response:
        return cls(b"", status=status, headers={"Location": location})
