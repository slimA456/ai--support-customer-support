
import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler

from request_context import get_request_id


BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "application.log"


class RequestIDFilter(logging.Filter):

    def filter(
        self,
        record: logging.LogRecord
    ) -> bool:

        record.request_id = get_request_id()

        return True


def setup_logging() -> logging.Logger:

    logger = logging.getLogger("customer_support")

    logger.setLevel(logging.INFO)

    logger.propagate = False

    if logger.handlers:

        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | request_id=%(request_id)s | "
        "%(message)s"
    )

    request_filter = RequestIDFilter()

    console_handler = logging.StreamHandler()

    console_handler.setLevel(logging.INFO)

    console_handler.setFormatter(formatter)

    console_handler.addFilter(request_filter)

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    file_handler.setLevel(logging.INFO)

    file_handler.setFormatter(formatter)

    file_handler.addFilter(request_filter)

    logger.addHandler(console_handler)

    logger.addHandler(file_handler)

    return logger


logger = setup_logging()
