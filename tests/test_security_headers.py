import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from main import app
from middleware import request_tracking_middleware
from exception_handlers import register_exception_handlers


def assert_security_headers(response):

    assert response.headers["Cache-Control"] == "no-store"

    assert response.headers["X-Content-Type-Options"] == "nosniff"

    assert response.headers["X-Frame-Options"] == "DENY"

    assert response.headers["Content-Security-Policy"] == (
        "frame-ancestors 'none'"
    )

    assert response.headers["Referrer-Policy"] == "no-referrer"


@pytest.mark.parametrize(
    "method, path, status_code",
    [
        ("GET", "/", 200),
        ("GET", "/auth/me", 401),
        ("GET", "/nonexistent-security-test", 404),
        ("POST", "/auth/login", 422),
    ]
)
def test_api_security_headers(
    method,
    path,
    status_code
):

    with TestClient(app) as client:

        response = client.request(
            method,
            path
        )

    assert response.status_code == status_code

    assert_security_headers(response)

    assert "X-Request-ID" in response.headers


def test_unexpected_error_has_security_headers():

    test_app = FastAPI()

    test_app.middleware("http")(
        request_tracking_middleware
    )

    register_exception_handlers(test_app)

    @test_app.get("/failure")
    def simulated_failure():

        raise RuntimeError("Sensitive internal information")

    with TestClient(
        test_app,
        raise_server_exceptions=False
    ) as client:

        response = client.get("/failure")

    assert response.status_code == 500

    assert response.json() == {
        "detail": "Internal server error"
    }

    assert_security_headers(response)

    assert "X-Request-ID" in response.headers
