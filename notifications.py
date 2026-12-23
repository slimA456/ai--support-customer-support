
import os

from sqlalchemy import select
from database import SessionLocal
from models import Customer, Order, SupportTicket
from email_service import send_email
from logging_config import logger


def notify_ticket_created(ticket_id: int) -> None:

    try:

        logger.info(
            "Support ticket notification started | ticket_id=%s",
            ticket_id
        )

        email_enabled = (
            os.getenv("EMAIL_ENABLED", "false")
            .strip()
            .lower() == "true"
        )

        if not email_enabled:

            logger.info(
                "Email notification disabled | ticket_id=%s",
                ticket_id
            )

            return

        with SessionLocal() as db:

            statement = (
                select(
                    Customer.name,
                    Customer.email
                )
                .select_from(SupportTicket)
                .join(
                    Order,
                    SupportTicket.order_id == Order.id
                )
                .join(
                    Customer,
                    Order.customer_id == Customer.id
                )
                .where(
                    SupportTicket.id == ticket_id
                )
            )

            customer = db.execute(
                statement
            ).one_or_none()

            if customer is None:

                logger.warning(
                    "Notification customer not found | ticket_id=%s",
                    ticket_id
                )

                return

            customer_name = customer.name
            customer_email = customer.email

        subject = (
            f"Support Ticket #{ticket_id} Confirmation"
        )

        body = (
            f"Hello {customer_name},\n\n"
            f"Your support ticket #{ticket_id} "
            "has been successfully created.\n\n"
            "Our support team will review your request "
            "and provide assistance.\n\n"
            "Thank you,\n"
            "Customer Support Team"
        )

        delivered = send_email(
            recipient=customer_email,
            subject=subject,
            body=body
        )

        if delivered:

            logger.info(
                "Support ticket email accepted | ticket_id=%s",
                ticket_id
            )

        else:

            logger.warning(
                "Support ticket email unsuccessful | ticket_id=%s",
                ticket_id
            )

    except Exception:

        logger.exception(
            "Support ticket notification failed | ticket_id=%s",
            ticket_id
        )
