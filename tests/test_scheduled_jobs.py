from unittest.mock import patch

from sqlalchemy.orm import sessionmaker

from scheduled_jobs import run_support_report


def test_scheduled_report_success(db_session, test_engine):

    TestSession = sessionmaker(bind=test_engine)

    with patch(
        "scheduled_jobs.SessionLocal",
        TestSession
    ):

        with patch(
            "scheduled_jobs.logger.info"
        ) as logger:

            result = run_support_report()

            assert result is True

            assert logger.call_count == 2


def test_scheduled_report_database_failure():

    with patch(
        "scheduled_jobs.SessionLocal",
        side_effect=RuntimeError("Database unavailable")
    ):

        with patch(
            "scheduled_jobs.logger.exception"
        ) as logger:

            result = run_support_report()

            assert result is False

            logger.assert_called_once_with(
                "Scheduled support report failed"
            )


def test_scheduled_report_closes_database_session():

    with patch(
        "scheduled_jobs.SessionLocal"
    ) as session:

        context = session.return_value

        with patch(
            "scheduled_jobs.generate_support_report",
            return_value={
                "total_tickets": 0,
                "tickets_by_status": {}
            }
        ):

            result = run_support_report()

            assert result is True

            context.__enter__.assert_called_once()
            context.__exit__.assert_called_once()


def test_reporting_failure_closes_database_session():

    with patch(
        "scheduled_jobs.SessionLocal"
    ) as session:

        context = session.return_value

        with patch(
            "scheduled_jobs.generate_support_report",
            side_effect=RuntimeError("Report failed")
        ):

            result = run_support_report()

            assert result is False

            context.__exit__.assert_called_once()
