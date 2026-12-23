
import pytest

from unittest.mock import patch

from email_service import send_email


@pytest.fixture
def email_config(monkeypatch):

    settings = {
        "EMAIL_ENABLED": "true",
        "SMTP_HOST": "smtp.example.com",
        "SMTP_PORT": "587",
        "SMTP_USERNAME": "test-user",
        "SMTP_PASSWORD": "test-password",
        "SMTP_FROM": "support@example.com",
        "SMTP_TIMEOUT": "15",
    }

    for key, value in settings.items():

        monkeypatch.setenv(key, value)


def test_disabled_email_does_not_connect(
    monkeypatch,
):

    monkeypatch.setenv(
        "EMAIL_ENABLED",
        "false"
    )

    with patch(
        "email_service.smtplib.SMTP"
    ) as smtp:

        result = send_email(
            "customer@example.com",
            "Test",
            "Hello"
        )

        assert result is False

        smtp.assert_not_called()


def test_missing_configuration_blocks_email(
    email_config,
    monkeypatch,
):

    monkeypatch.delenv(
        "SMTP_PASSWORD",
        raising=False
    )

    with patch(
        "email_service.smtplib.SMTP"
    ) as smtp:

        result = send_email(
            "customer@example.com",
            "Test",
            "Hello"
        )

        assert result is False

        smtp.assert_not_called()


def test_email_sent_successfully(email_config):

    with patch(
        "email_service.smtplib.SMTP"
    ) as smtp:

        server = smtp.return_value.__enter__.return_value

        server.send_message.return_value = {}

        result = send_email(
            "customer@example.com",
            "Ticket Confirmation",
            "Your ticket was created."
        )

        assert result is True

        smtp.assert_called_once_with(
            host="smtp.example.com",
            port=587,
            timeout=15
        )

        server.starttls.assert_called_once()

        server.login.assert_called_once_with(
            "test-user",
            "test-password"
        )

        server.send_message.assert_called_once()

        message = server.send_message.call_args.args[0]

        assert message["To"] == "customer@example.com"

        assert message["From"] == "support@example.com"

        assert message["Subject"] == "Ticket Confirmation"

        assert "Your ticket was created." in (
            message.get_content()
        )


def test_smtp_connection_failure(email_config):

    with patch(
        "email_service.smtplib.SMTP",
        side_effect=ConnectionError(
            "Connection unavailable"
        )
    ):

        result = send_email(
            "customer@example.com",
            "Test",
            "Hello"
        )

        assert result is False


def test_smtp_authentication_failure(email_config):

    with patch(
        "email_service.smtplib.SMTP"
    ) as smtp:

        server = smtp.return_value.__enter__.return_value

        server.login.side_effect = RuntimeError(
            "Authentication failed"
        )

        result = send_email(
            "customer@example.com",
            "Test",
            "Hello"
        )

        assert result is False

        server.send_message.assert_not_called()


def test_refused_recipient(email_config):

    with patch(
        "email_service.smtplib.SMTP"
    ) as smtp:

        server = smtp.return_value.__enter__.return_value

        server.send_message.return_value = {
            "customer@example.com": (
                550,
                b"Recipient refused"
            )
        }

        result = send_email(
            "customer@example.com",
            "Test",
            "Hello"
        )

        assert result is False


def test_tls_failure_blocks_authentication(
    email_config,
):

    with patch(
        "email_service.smtplib.SMTP"
    ) as smtp:

        server = smtp.return_value.__enter__.return_value

        server.starttls.side_effect = RuntimeError(
            "TLS failed"
        )

        result = send_email(
            "customer@example.com",
            "Test",
            "Hello"
        )

        assert result is False

        server.login.assert_not_called()

        server.send_message.assert_not_called()
