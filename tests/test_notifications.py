from unittest.mock import patch

import pytest
from sqlalchemy.orm import sessionmaker

from models import Customer, Order, SupportTicket
from notifications import notify_ticket_created
from test_approvals import approval_context, confirm_request


@pytest.fixture
def notification_database(db_session, test_engine, monkeypatch):

    TestSession = sessionmaker(bind=test_engine)

    monkeypatch.setattr(
        "notifications.SessionLocal",
        TestSession
    )

    monkeypatch.setenv("EMAIL_ENABLED", "true")

    return db_session


@pytest.fixture
def ticket_context(notification_database):

    db = notification_database

    customer = Customer(
        name="John Customer",
        email="john@example.com"
    )

    db.add(customer)
    db.flush()

    order = Order(
        customer_id=customer.id,
        product_name="Laptop",
        status="delivered"
    )

    db.add(order)
    db.flush()

    ticket = SupportTicket(
        order_id=order.id,
        complaint="Product is damaged",
        status="open"
    )

    db.add(ticket)
    db.commit()

    return {
        "ticket_id": ticket.id,
        "customer_name": customer.name,
        "customer_email": customer.email,
    }


def test_notification_uses_correct_customer(ticket_context):

    with patch(
        "notifications.send_email",
        return_value=True
    ) as email:

        notify_ticket_created(ticket_context["ticket_id"])

        email.assert_called_once()

        arguments = email.call_args.kwargs

        assert arguments["recipient"] == ticket_context["customer_email"]

        assert str(ticket_context["ticket_id"]) in arguments["subject"]

        assert ticket_context["customer_name"] in arguments["body"]


def test_missing_ticket_sends_no_email(notification_database):

    with patch("notifications.send_email") as email:

        notify_ticket_created(999999)

        email.assert_not_called()


def test_disabled_notification_avoids_database(monkeypatch):

    monkeypatch.setenv("EMAIL_ENABLED", "false")

    with patch("notifications.SessionLocal") as session:

        with patch("notifications.send_email") as email:

            notify_ticket_created(15)

            session.assert_not_called()
            email.assert_not_called()


def test_email_failure_is_logged(ticket_context):

    with patch("notifications.send_email", return_value=False):

        with patch("notifications.logger.warning") as warning:

            notify_ticket_created(ticket_context["ticket_id"])

            warning.assert_called_once_with(
                "Support ticket email unsuccessful | ticket_id=%s",
                ticket_context["ticket_id"]
            )


def test_database_failure_is_logged(monkeypatch):

    monkeypatch.setenv("EMAIL_ENABLED", "true")

    with patch(
        "notifications.SessionLocal",
        side_effect=RuntimeError("Database unavailable")
    ):

        with patch("notifications.send_email") as email:

            with patch("notifications.logger.exception") as error:

                notify_ticket_created(15)

                email.assert_not_called()

                error.assert_called_once_with(
                    "Support ticket notification failed | ticket_id=%s",
                    15
                )


def test_approval_triggers_customer_email(
    db_client,
    approval_context,
    notification_database,
):

    with patch(
        "notifications.send_email",
        return_value=True
    ) as email:

        response = confirm_request(
            db_client,
            approval_context,
            approved=True
        )

        assert response.status_code == 200

        result = response.json()

        assert result["ticket_created"] is True

        ticket_id = result["ticket_id"]

        db = notification_database
        db.expire_all()

        customer = db.get(
            Customer,
            approval_context["customer_a"]["customer_id"]
        )

        assert customer is not None

        email.assert_called_once()

        arguments = email.call_args.kwargs

        assert arguments["recipient"] == customer.email

        assert str(ticket_id) in arguments["subject"]


def test_repeated_approval_sends_one_email(
    db_client,
    approval_context,
    notification_database,
):

    with patch(
        "notifications.send_email",
        return_value=True
    ) as email:

        first = confirm_request(
            db_client,
            approval_context,
            approved=True
        )

        second = confirm_request(
            db_client,
            approval_context,
            approved=True
        )

        assert first.status_code == 200
        assert second.status_code == 200

        assert first.json()["ticket_id"] == second.json()["ticket_id"]

        email.assert_called_once()
