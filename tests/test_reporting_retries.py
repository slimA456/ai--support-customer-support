from unittest.mock import MagicMock, patch

from sqlalchemy.exc import DBAPIError

from scheduled_jobs import run_support_report


class FakePostgresError(Exception):

    def __init__(self, pgcode):

        super().__init__("Simulated database failure")

        self.pgcode = pgcode


def database_error(sqlstate):

    return DBAPIError(
        statement=None,
        params=None,
        orig=FakePostgresError(sqlstate)
    )


def sample_report():

    return {
        "total_tickets": 9,
        "tickets_by_status": {"open": 9}
    }


def test_report_recovers_from_transient_failure():

    with patch(
        "scheduled_jobs.SessionLocal"
    ) as session:

        with patch(
            "scheduled_jobs.generate_support_report",
            side_effect=[
                database_error("08006"),
                sample_report()
            ]
        ) as report:

            with patch("retry_service.time.sleep") as sleep:

                result = run_support_report()

                assert result is True
                assert report.call_count == 2
                assert session.call_count == 2

                sleep.assert_called_once()


def test_report_does_not_retry_permanent_failure():

    with patch(
        "scheduled_jobs.SessionLocal"
    ) as session:

        with patch(
            "scheduled_jobs.generate_support_report",
            side_effect=database_error("42501")
        ) as report:

            with patch("retry_service.time.sleep") as sleep:

                result = run_support_report()

                assert result is False

                report.assert_called_once()
                session.assert_called_once()
                sleep.assert_not_called()


def test_report_stops_after_maximum_attempts():

    with patch(
        "scheduled_jobs.SessionLocal"
    ) as session:

        with patch(
            "scheduled_jobs.generate_support_report",
            side_effect=database_error("08006")
        ) as report:

            with patch("retry_service.time.sleep") as sleep:

                result = run_support_report()

                assert result is False
                assert report.call_count == 3
                assert session.call_count == 3
                assert sleep.call_count == 2


def test_retry_creates_fresh_database_session():

    first_session = MagicMock()
    second_session = MagicMock()

    with patch(
        "scheduled_jobs.SessionLocal",
        side_effect=[
            first_session,
            second_session
        ]
    ):

        with patch(
            "scheduled_jobs.generate_support_report",
            side_effect=[
                database_error("08006"),
                sample_report()
            ]
        ) as report:

            with patch("retry_service.time.sleep"):

                result = run_support_report()

                assert result is True

                first_session.__exit__.assert_called_once()
                second_session.__exit__.assert_called_once()

                first_db = report.call_args_list[0].args[0]
                second_db = report.call_args_list[1].args[0]

                assert first_db is not second_db


def test_report_recovers_from_connection_creation_failure():

    with patch(
        "scheduled_jobs.SessionLocal",
        side_effect=[
            database_error("08001"),
            MagicMock()
        ]
    ) as session:

        with patch(
            "scheduled_jobs.generate_support_report",
            return_value=sample_report()
        ) as report:

            with patch("retry_service.time.sleep") as sleep:

                result = run_support_report()

                assert result is True
                assert session.call_count == 2

                report.assert_called_once()
                sleep.assert_called_once()
