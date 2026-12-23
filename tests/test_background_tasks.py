
import pytest

from unittest.mock import patch

from test_approvals import (
    approval_context,
    confirm_request,
)

from notifications import notify_ticket_created


def test_successful_approval_sends_notification(
    db_client,
    approval_context,
):

    with patch(
        "approval_routes.notify_ticket_created"
    ) as mock_notification:

        response = confirm_request(
            db_client,
            approval_context,
        )

        assert response.status_code == 200

        result = response.json()

        assert result["ticket_created"] is True

        mock_notification.assert_called_once_with(
            result["ticket_id"]
        )


def test_rejected_approval_sends_no_notification(
    db_client,
    approval_context,
):

    with patch(
        "approval_routes.notify_ticket_created"
    ) as mock_notification:

        response = confirm_request(
            db_client,
            approval_context,
            approved=False,
        )

        assert response.status_code == 200

        assert response.json()["status"] == "rejected"

        mock_notification.assert_not_called()


def test_repeated_approval_sends_one_notification(
    db_client,
    approval_context,
):

    with patch(
        "approval_routes.notify_ticket_created"
    ) as mock_notification:

        first = confirm_request(
            db_client,
            approval_context,
        )

        second = confirm_request(
            db_client,
            approval_context,
        )

        assert first.status_code == 200

        assert second.status_code == 200

        assert first.json()["ticket_id"] == (
            second.json()["ticket_id"]
        )

        mock_notification.assert_called_once_with(
            first.json()["ticket_id"]
        )


def test_unauthorized_approval_sends_no_notification(
    db_client,
    approval_context,
):

    with patch(
        "approval_routes.notify_ticket_created"
    ) as mock_notification:

        response = confirm_request(
            db_client,
            approval_context,
            headers=approval_context[
                "customer_b"
            ]["headers"],
        )

        assert response.status_code in (403, 404)

        mock_notification.assert_not_called()


def test_failed_transaction_sends_no_notification(
    db_client,
    approval_context,
):

    with patch(
        "approval_routes.confirm_support_ticket",
        side_effect=RuntimeError(
            "Simulated transaction failure"
        ),
    ):

        with patch(
            "approval_routes.notify_ticket_created"
        ) as mock_notification:

            try:

                response = confirm_request(
                    db_client,
                    approval_context,
                )

            except RuntimeError as error:

                assert str(error) == (
                    "Simulated transaction failure"
                )

            else:

                assert response.status_code == 500

            mock_notification.assert_not_called()


def test_notification_failure_is_logged():

    with patch(
        "notifications.logger"
    ) as mock_logger:

        mock_logger.info.side_effect = RuntimeError(
            "Simulated notification failure"
        )

        notify_ticket_created(15)

        mock_logger.exception.assert_called_once_with(
            "Support ticket notification failed | ticket_id=%s",
            15,
        )
