from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from tennis_scoreboard.domain.exceptions import (
    DatabaseOperationError,
    DatabaseUnavailableError,
)


@contextmanager
def db_errors(operation: str):
    try:
        yield
    except IntegrityError as exc:
        raise DatabaseOperationError(operation) from exc
    except OperationalError as exc:
        raise DatabaseUnavailableError() from exc
    except SQLAlchemyError as exc:
        raise DatabaseOperationError(operation) from exc
