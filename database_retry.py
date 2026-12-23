from sqlalchemy.exc import DBAPIError


class TransientDatabaseError(Exception):

    pass


RETRYABLE_SQLSTATES = {
    "08000",
    "08001",
    "08003",
    "08006",
    "57P03",
    "40001",
    "40P01"
}


def is_retryable_database_error(
    error: DBAPIError
) -> bool:

    original_error = error.orig

    sqlstate = (
        getattr(original_error, "sqlstate", None)
        or getattr(original_error, "pgcode", None)
    )

    if sqlstate is not None:

        return sqlstate in RETRYABLE_SQLSTATES

    return bool(error.connection_invalidated)
