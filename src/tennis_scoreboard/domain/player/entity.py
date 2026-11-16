from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Player:
    id: int | None = None
    name: str = ""

    @classmethod
    def create(cls, name: str) -> Player:
        return cls(
            name=name,
        )

    def __str__(self) -> str:
        return self.name
