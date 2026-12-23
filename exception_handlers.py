
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from starlette.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from logging_config import logger
from security_headers import apply_security_headers


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException
    ):

        if exc.status_code >= 500:

            logger.error(
                "HTTP server error | status=%s",
                exc.status_code
            )

        elif exc.status_code >= 400:

            logger.warning(
                "HTTP client error | status=%s",
                exc.status_code
            )

        detail = exc.detail

        if exc.status_code >= 500:

            detail = "Service temporarily unavailable"

        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": detail},
            headers=exc.headers
        )


    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):

        logger.warning("Request validation failed")

        return JSONResponse(
            status_code=422,
            content={
                "detail": "Invalid request data"
            }
        )


    @app.exception_handler(SQLAlchemyError)
    async def database_exception_handler(
        request: Request,
        exc: SQLAlchemyError
    ):

        logger.error(
            "Database operation failed | type=%s",
            type(exc).__name__
        )

        return JSONResponse(
            status_code=500,
            content={
                "detail": "Database operation failed"
            }
        )


    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception
    ):

        logger.error(
            "Unexpected application error | type=%s",
            type(exc).__name__
        )

        response = JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error"
            }
        )

        request_id = getattr(
            request.state,
            "request_id",
            None
        )

        if request_id:
            response.headers["X-Request-ID"] = request_id

        return apply_security_headers(response)
