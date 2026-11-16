import os
from dataclasses import dataclass

from dotenv import find_dotenv, load_dotenv


@dataclass(frozen=True)
class Settings:
    db_user: str
    db_pass: str
    db_host: str
    db_port: int
    db_name: str
    api_host: str
    api_port: int


def load_settings() -> Settings:
    env_file = os.getenv("ENV_FILE") or find_dotenv(usecwd=True)
    if env_file:
        load_dotenv(env_file, override=False)

    def req(key: str) -> str:
        value = os.getenv(key)
        if not value:
            raise RuntimeError(
                f"Переменная окружения {key} не задана. "
                f"Проверь .env ('не найден: '{env_file or '.env'})"
            )
        return value

    return Settings(
        db_user=req("MYSQL_USER"),
        db_pass=req("MYSQL_PASS"),
        db_host=req("MYSQL_HOST"),
        db_port=int(req("MYSQL_PORT")),
        db_name=req("MYSQL_NAME"),
        api_host=os.getenv("API_HOST", "0.0.0.0"),
        api_port=int(os.getenv("API_PORT", "8000")),
    )
