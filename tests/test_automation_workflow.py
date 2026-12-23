import json

from unittest.mock import patch

from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import sessionmaker

from models import Customer

from reporting_service import generate_support_report
from scheduled_jobs import run_support_report

from test_approvals import (
    approval_context,
    confirm_request
)


class TemporaryDatabaseFailure(Exception):

    pgcode = "08006"


def test_complete_automation_workflow(
    db_client,
    db_session,
    test_engine,
    approval_context,
    monkeypatch
):

    TestSession = sessionmaker(
        bind=test_engine
    )

    monkeypatch.setattr(
        "notifications.SessionLocal",
        TestSession
    )

    monkeypatch.setattr(
        "scheduled_jobs.SessionLocal",
        TestSession
    )

    monkeypatch.setenv(
        "EMAIL_ENABLED",
        "true"
    )

    monkeypatch.setenv(
        "SCHEDULER_ENABLED",
        "false"
    )

    # Stage 1: Approve the support ticket.

    with patch(
        "notifications.send_email",
        return_value=True
    ) as email:

        first = confirm_request(
            db_client,
            approval_context,
            approved=True
        )

        assert first.status_code == 200

        result = first.json()

        assert result["ticket_created"] is True

        ticket_id = result["ticket_id"]

        # Stage 2: Repeat the same approval.

        second = confirm_request(
            db_client,
            approval_context,
            approved=True
        )

        assert second.status_code == 200

        assert second.json()["ticket_id"] == ticket_id

        # Stage 3: Verify email recipient.

        customer = db_session.get(
            Customer,
            approval_context["customer_a"]["customer_id"]
        )

        assert customer is not None

        email.assert_called_once()

        arguments = email.call_args.kwargs

        assert arguments["recipient"] == customer.email

        assert str(ticket_id) in arguments["subject"]

    # Stage 4: Simulate a temporary reporting failure.

    attempts = 0

    def unreliable_report(db):

        nonlocal attempts

        attempts += 1

        if attempts == 1:

            raise DBAPIError(
                statement=None,
                params=None,
                orig=TemporaryDatabaseFailure()
            )

        return generate_support_report(db)

    # Stage 5: Execute report with automatic recovery.

    with patch(
        "scheduled_jobs.generate_support_report",
        side_effect=unreliable_report
    ):

        with patch(
            "retry_service.time.sleep"
        ) as sleep:

            with patch(
                "scheduled_jobs.logger.info"
            ) as logger:

                success = run_support_report()

                assert success is True

                assert attempts == 2

                sleep.assert_called_once()

                message = logger.call_args.args

                assert message[0] == (
                    "Support report generated | report=%s"
                )

                report = json.loads(message[1])

                assert report["total_tickets"] == 1

                assert report["tickets_by_status"] == {
                    "open": 1
                }
