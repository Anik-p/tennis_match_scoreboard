# 🎾 Tennis Match Scoreboard

[![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python)](https://www.python.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-green)](https://www.sqlalchemy.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)](https://www.docker.com/)
[![Pytest](https://img.shields.io/badge/Tests-Pytest-yellow)](https://docs.pytest.org/)

Веб-приложение для подсчета счета теннисного матча. Проект реализован на чистом Python без использования веб-фреймворков (Django/FastAPI).

Учебный проект из [Python Backend Roadmap Сергея Жукова](https://zhukovsd.github.io/python-backend-learning-course/).

## Стек

- Python 3.12+
- MySQL 8.0 + SQLAlchemy 2.0 (PyMySQL)
- Alembic (миграции)
- Jinja2 (шаблоны)
- [uv](https://docs.astral.sh/uv/) (менеджер зависимостей и окружения)
- Docker / Docker Compose
- Pytest, Ruff

## Требования

- **для запуска в Docker:** Docker и Docker Compose
- **для локального запуска:** [uv](https://docs.astral.sh/uv/), Python 3.12+, MySQL 8.0

## 📦 Запуск через Docker

Проект полностью контейнеризирован. Для запуска вам понадобятся только Docker и Docker Compose.


### 1. Настройка окружения
Создайте файл `.env` в корневом каталоге проекта и заполните его по следующему шаблону:

```env
MYSQL_USER=root
MYSQL_PASS=your_password
MYSQL_HOST=db
MYSQL_NAME=tennis
MYSQL_PORT=3306
API_HOST=0.0.0.0
API_PORT=8000
```

### 2. Запуск приложения
Выполните команду в терминале:

```bash
docker compose up --build
```

**Что произойдет автоматически:**
1. Развернётся и инициализируется контейнер MySQL.
2. Healthcheck дождётся готовности БД.
3. Накатятся миграции Alembic.
4. Запустится веб-сервер на порту 8000.

Приложение будет доступно в браузере по адресу: **http://127.0.0.1:8000/**

## 📦 Локальный запуск через uv

> Нужен запущенный MySQL. В `.env` укажите `MYSQL_HOST=127.0.0.1`
>
>(значение `db` работает только внутри сети Docker Compose).
>



1. Установить зависимости (uv создаст .venv по uv.lock)

```bash
uv sync
```

2. Накатить миграции (нужен запущенный MySQL и заполненный .env)

```bash
uv run alembic upgrade head
```

3. Запустить приложение

```bash
uv run tennis-scoreboard
```
Приложение будет доступно в браузере по адресу: **`http://127.0.0.1:8000/`**


## 🧪 Тестирование

Бизнес-логика подсчета теннисных очков (геймы, сеты, тай-брейки) покрыта юнит-тестами.

```bash
uv run pytest -m "not integration" 
```

Линтинг и форматирование:

```bash
uv run ruff check .
uv run ruff format .
```

## 📂 Структура проекта

```text

├── src/
│   └── tennis_scoreboard/
│       ├── domain/          # Сущности, Value Objects, исключения, enums
│       ├── application/     # Сервисы, интерфейсы (Protocol), валидаторы
│       ├── infrastructure/  # Репозитории, UoW, модели SQLAlchemy, БД
│       ├── web/             # Контроллеры, HTTP-сервер, роутер, templates (Jinja2-шаблоны), static (CSS, JS, изображения)
│       ├── config.py        # Загрузка конфига из окружения
│       └── main.py          # Точка входа
│
├── migrations/          # Alembic-миграции
├── tests/
├── docker-compose.yml
├── Dockerfile
├── alembic.ini
├── pyproject.toml
└── uv.lock

```

## Эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Главная страница |
| GET | `/new-match` | Форма создания нового матча |
| POST | `/new-match` | Создание матча (обработка формы) |
| GET | `/match-score?uuid=...` | Страница счёта текущего матча |
| POST | `/match-score?uuid=...` | Начисление очка игроку |
| GET | `/matches` | Список завершённых матчей (с пагинацией и фильтром) |



## 📚 Источники

Учебный проект, созданный в рамках курса:
[Python Backend Roadmap Сергея Жукова](https://zhukovsd.github.io/python-backend-learning-course/?spm=a2ty_o01.29997173.0.0.2d86c921j410Y5).