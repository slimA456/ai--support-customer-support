
import pytest

from uuid import UUID
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


def test_home_status_code(client):

    response = client.get("/")

    assert response.status_code == 200


def test_home_response_body(client):

    response = client.get("/")

    assert response.json() == {
        "message": "AI Customer Support is running"
    }


def test_request_id_header(client):

    response = client.get("/")

    request_id = response.headers["X-Request-ID"]

    assert UUID(request_id).version == 4


def test_processing_time_header(client):

    response = client.get("/")

    duration = float(
        response.headers["X-Process-Time-MS"]
    )

    assert duration >= 0


def test_unique_request_ids(client):

    first_response = client.get("/")

    second_response = client.get("/")

    first_id = first_response.headers["X-Request-ID"]

    second_id = second_response.headers["X-Request-ID"]

    assert first_id != second_id


def test_nonexistent_endpoint(client):

    response = client.get("/nonexistent-endpoint")

    assert response.status_code == 404

    assert response.json() == {
        "detail": "Not Found"
    }


def test_unsupported_http_method(client):

    response = client.post("/")

    assert response.status_code == 405


def test_error_response_has_request_id(client):

    response = client.get("/nonexistent-endpoint")

    assert response.status_code == 404

    assert "X-Request-ID" in response.headers
