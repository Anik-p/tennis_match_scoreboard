from __future__ import annotations

import re
from pathlib import Path

from tennis_scoreboard.domain.exceptions import (
    DataValidatorError,
    IncorrectInputNameError,
    MissingRequiredFieldError,
)


class InputValidator:
    def __init__(self):
        self.words = self._profanity_words()

    def _profanity_words(self) -> set[str]:
        dir_path = Path(__file__).parent.resolve()
        data_ru = dir_path / "data" / "ru.txt"
        data_en = dir_path / "data" / "en.txt"

        if not data_ru.exists():
            raise DataValidatorError("ru.txt")
        if not data_en.exists():
            raise DataValidatorError("en.txt")

        set_words = set()
        with open(data_ru, encoding="utf-8") as f:
            set_words.update([row.strip().lower() for row in f])
        with open(data_en, encoding="utf-8") as f:
            set_words.update([row.strip().lower() for row in f])

        return set_words

    def validate_name_players(self, name_p1: str, name_p2: str) -> None:
        name_p1 = name_p1.casefold().replace("ё", "е")
        name_p2 = name_p2.casefold().replace("ё", "е")
        if name_p1 == name_p2:
            raise IncorrectInputNameError("Players' nicknames must not be the same.")
        self._validate_name(name_p1)
        self._validate_name(name_p2)

    def _validate_name(self, name: str) -> None:
        if not name:
            raise MissingRequiredFieldError()
        if len(name) < 3:
            raise IncorrectInputNameError("Name must be at least 3 characters long")
        if len(name) > 20:
            raise IncorrectInputNameError(
                "Name must be no more than 20 characters long"
            )
        if not all(row.isalpha() for row in name.split()):
            raise IncorrectInputNameError("Name must contain only letters")
        if self._validate_profanity_words(name):
            raise IncorrectInputNameError(f"The word '{name}' contains profanity")

    def _validate_profanity_words(self, text: str) -> bool:
        return any(re.search(rf"\b{re.escape(word)}\b", text) for word in self.words)
