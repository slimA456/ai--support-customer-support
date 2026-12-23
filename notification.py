
from logging_config import logger


def notify_ticket_created(ticket_id: int) -> None:

    try:

        logger.info(
            "Support ticket notification started | ticket_id=%s",
            ticket_id
        )

        # Simulated notification delivery.
        # Actual email delivery will be added in Lesson 18B.

        logger.info(
            "Support ticket notification simulated | ticket_id=%s",
            ticket_id
        )

    except Exception:

        logger.exception(
            "Support ticket notification failed | ticket_id=%s",
            ticket_id
        )
