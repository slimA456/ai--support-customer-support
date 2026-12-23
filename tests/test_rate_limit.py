import pytest

from fastapi import HTTPException
from fastapi.testclient import TestClient

from main import app

from rate_limit import (
    SlidingWindowRateLimiter,
    enforce_login_limit,
    enforce_chat_limit
)


def test_rate_limit_blocks_excess_requests():

    limiter = SlidingWindowRateLimiter()

    assert limiter.consume("customer:1", 2) is None

    assert limiter.consume("customer:1", 2) is None

    assert limiter.consume("customer:1", 2) is not None


def test_requests_recover_after_window_expires():

    current_time = [0.0]

    limiter = SlidingWindowRateLimiter(
        clock=lambda: current_time[0]
    )

    assert limiter.consume("customer:1", 1) is None

    assert limiter.consume("customer:1", 1) == 60

    current_time[0] = 60.0

    assert limiter.consume("customer:1", 1) is None


def test_customers_have_independent_limits():

    limiter = SlidingWindowRateLimiter()

    assert limiter.consume("customer:1", 1) is None

    assert limiter.consume("customer:1", 1) is not None

    assert limiter.consume("customer:2", 1) is None


def test_rate_limiter_has_bounded_storage():

    current_time = [0.0]

    limiter = SlidingWindowRateLimiter(
        max_keys=1,
        clock=lambda: current_time[0]
    )

    assert limiter.consume("first", 1) is None

    assert limiter.consume("second", 1) is not None

    current_time[0] = 61.0

    assert limiter.consume("second", 1) is None


def test_login_endpoint_rejects_excess_requests():

    with TestClient(app) as client:

        for _ in range(20):

            response = client.post(
                "/auth/login",
                json={}
            )

            assert response.status_code == 422

        response = client.post(
            "/auth/login",
            json={}
        )

    assert response.status_code == 429

    assert int(response.headers["Retry-After"]) > 0

    assert response.headers["Cache-Control"] == "no-store"


def test_login_account_limit_normalizes_email():

    for _ in range(10):

        enforce_login_limit("customer@example.com")

    with pytest.raises(HTTPException) as error:

        enforce_login_limit("CUSTOMER@example.com")

    assert error.value.status_code == 429


def test_chat_customer_limit():

    for _ in range(10):

        enforce_chat_limit(1)

    with pytest.raises(HTTPException) as error:

        enforce_chat_limit(1)

    assert error.value.status_code == 429


def test_global_chat_limit():

    for customer_id in range(1, 4):

        for _ in range(10):

            enforce_chat_limit(customer_id)

    with pytest.raises(HTTPException) as error:

        enforce_chat_limit(4)

    assert error.value.status_code == 429
