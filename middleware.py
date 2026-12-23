
from uuid import uuid4
from time import perf_counter

from fastapi import Request

from logging_config import logger
from security_headers import apply_security_headers
from rate_limit import check_public_rate_limit
from request_context import request_id_context


async def request_tracking_middleware(
    request: Request,
    call_next
):

    request_id = str(uuid4())

    token = request_id_context.set(request_id)

    request.state.request_id = request_id

    start_time = perf_counter()

    logger.info(
        "Request started | method=%s",
        request.method
    )

    try:

        response = check_public_rate_limit(request)

        if response is None:

            response = await call_next(request)

        duration_ms = (
            perf_counter() - start_time
        ) * 1000

        response.headers["X-Request-ID"] = request_id

        response.headers["X-Process-Time-MS"] = (
            f"{duration_ms:.2f}"
        )

        logger.info(
            "Request completed | method=%s | "
            "status=%s | duration_ms=%.2f",
            request.method,
            response.status_code,
            duration_ms
        )

        return apply_security_headers(response)

    except Exception as error:

        duration_ms = (
            perf_counter() - start_time
        ) * 1000

        logger.error(
            "Request failed | type=%s | duration_ms=%.2f",
            type(error).__name__,
            duration_ms
        )

        raise

    finally:

        request_id_context.reset(token)
