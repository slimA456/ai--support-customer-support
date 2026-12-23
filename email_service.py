
import os
import ssl
import smtplib

from pathlib import Path
from email.message import EmailMessage

from dotenv import load_dotenv

from logging_config import logger


env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(env_path)


def send_email(
    recipient: str,
    subject: str,
    body: str,
) -> bool:

    email_enabled = (
        os.getenv("EMAIL_ENABLED", "false")
        .strip()
        .lower() == "true"
    )

    if not email_enabled:

        logger.info("Email delivery disabled")

        return False

    smtp_host = os.getenv("SMTP_HOST")

    smtp_username = os.getenv("SMTP_USERNAME")

    smtp_password = os.getenv("SMTP_PASSWORD")

    smtp_from = os.getenv("SMTP_FROM")

    if not all([
        smtp_host,
        smtp_username,
        smtp_password,
        smtp_from,
    ]):

        logger.error(
            "Email configuration is incomplete"
        )

        return False

    try:

        smtp_port = int(
            os.getenv("SMTP_PORT", "587")
        )

        smtp_timeout = int(
            os.getenv("SMTP_TIMEOUT", "15")
        )

        message = EmailMessage()

        message["From"] = smtp_from

        message["To"] = recipient

        message["Subject"] = subject

        message.set_content(body)

        tls_context = ssl.create_default_context()

        with smtplib.SMTP(
            host=smtp_host,
            port=smtp_port,
            timeout=smtp_timeout,
        ) as server:

            server.ehlo()

            server.starttls(
                context=tls_context
            )

            server.ehlo()

            server.login(
                smtp_username,
                smtp_password,
            )

            refused_recipients = server.send_message(
                message
            )

            if refused_recipients:

                logger.error(
                    "Email recipient refused"
                )

                return False

        logger.info(
            "Email accepted by SMTP server"
        )

        return True

    except Exception:

        logger.exception(
            "Email delivery failed"
        )

        return False
