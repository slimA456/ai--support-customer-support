import time
import random

from typing import Callable, TypeVar

from logging_config import logger


T = TypeVar("T")


def retry_operation(
    operation: Callable[[], T],
    retryable_exceptions: tuple[type[Exception], ...],
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 30.0,
    jitter: bool = True
) -> T:

    if max_attempts < 1:

        raise ValueError(
            "max_attempts must be at least 1"
        )

    if initial_delay <= 0:

        raise ValueError(
            "initial_delay must be positive"
        )

    if max_delay < initial_delay:

        raise ValueError(
            "max_delay cannot be below initial_delay"
        )

    delay = initial_delay

    for attempt in range(1, max_attempts + 1):

        try:

            return operation()

        except retryable_exceptions as error:

            if attempt == max_attempts:

                logger.error(
                    "Retry attempts exhausted | attempts=%s | error_type=%s",
                    attempt,
                    type(error).__name__
                )

                raise

            wait_time = delay

            if jitter:

                wait_time = random.uniform(
                    delay / 2,
                    delay
                )

            logger.warning(
                "Operation failed | attempt=%s/%s | retry_in=%.2fs | error_type=%s",
                attempt,
                max_attempts,
                wait_time,
                type(error).__name__
            )

            time.sleep(wait_time)

            delay = min(
                delay * 2,
                max_delay
            )

    raise RuntimeError(
        "Unexpected retry execution state"
    )
