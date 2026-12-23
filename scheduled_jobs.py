import json

from sqlalchemy.exc import DBAPIError

from database import SessionLocal
from reporting_service import generate_support_report
from retry_service import retry_operation

from database_retry import (
    TransientDatabaseError,
    is_retryable_database_error
)

from logging_config import logger


def fetch_support_report() -> dict:

    try:

        with SessionLocal() as db:

            return generate_support_report(db)

    except DBAPIError as error:

        if is_retryable_database_error(error):

            raise TransientDatabaseError(
                "Temporary database failure"
            ) from error

        raise


def run_support_report() -> bool:

    try:

        logger.info(
            "Scheduled support report started"
        )

        report = retry_operation(
            operation=fetch_support_report,
            retryable_exceptions=(
                TransientDatabaseError,
            ),
            max_attempts=3,
            initial_delay=1.0,
            max_delay=10.0,
            jitter=True
        )

        logger.info(
            "Support report generated | report=%s",
            json.dumps(report)
        )

        return True

    except Exception:

        logger.exception(
            "Scheduled support report failed"
        )

        return False
