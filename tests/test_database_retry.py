import pytest

from sqlalchemy.exc import DBAPIError

from database_retry import is_retryable_database_error


class FakePostgresError(Exception):

    def __init__(self, pgcode=None):

        super().__init__("Simulated PostgreSQL error")

        self.pgcode = pgcode


def make_database_error(
    sqlstate=None,
    invalidated=False
):

    return DBAPIError(
        statement=None,
        params=None,
        orig=FakePostgresError(sqlstate),
        connection_invalidated=invalidated
    )


@pytest.mark.parametrize(
    "sqlstate",
    [
        "08000",
        "08001",
        "08003",
        "08006",
        "57P03",
        "40001",
        "40P01"
    ]
)
def test_retryable_database_errors(sqlstate):

    error = make_database_error(sqlstate)

    assert is_retryable_database_error(error) is True


@pytest.mark.parametrize(
    "sqlstate",
    [
        "28P01",
        "42501",
        "42P01",
        "42601",
        "23505",
        "99999"
    ]
)
def test_permanent_database_errors(sqlstate):

    error = make_database_error(sqlstate)

    assert is_retryable_database_error(error) is False


def test_invalidated_connection_is_retryable():

    error = make_database_error(
        invalidated=True
    )

    assert is_retryable_database_error(error) is True


def test_unknown_database_error_is_not_retried():

    error = make_database_error()

    assert is_retryable_database_error(error) is False


def test_permanent_error_takes_precedence():

    error = make_database_error(
        sqlstate="28P01",
        invalidated=True
    )

    assert is_retryable_database_error(error) is False
