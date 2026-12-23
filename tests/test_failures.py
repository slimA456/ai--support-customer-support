
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest

from fastapi.testclient import TestClient

from groq import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
)

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

import main

from models import ConversationMessage
from conversation_models import Conversation


TEST_PASSWORD = "TestPassword123!"

PRIVATE_ERROR = "private-internal-diagnostic-value"


@pytest.fixture
def customer_headers(db_client):

    email = "failure-test@example.com"

    registration = db_client.post(
        "/auth/register",
        json={
            "email": email,
            "password": TEST_PASSWORD,
        },
    )

    assert registration.status_code == 201

    login = db_client.post(
        "/auth/login",
        json={
            "email": email,
            "password": TEST_PASSWORD,
        },
    )

    assert login.status_code == 200

    headers = {
        "Authorization": (
            f"Bearer {login.json()['access_token']}"
        )
    }

    profile = db_client.post(
        "/profile/create",
        json={"name": "Failure Test Customer"},
        headers=headers,
    )

    assert profile.status_code in (200, 201)

    return headers


@pytest.fixture
def fake_ai(monkeypatch):

    client = Mock()

    monkeypatch.setattr(
        main,
        "client",
        client,
    )

    return client.chat.completions.create


def send_chat(client, headers):

    return client.post(
        "/chat",
        json={"message": "Hello"},
        headers=headers,
    )


def make_provider_error(error_type):

    request = httpx.Request(
        "POST",
        "https://example.invalid",
    )

    if error_type == "connection":

        return APIConnectionError(
            message=PRIVATE_ERROR,
            request=request,
        )

    if error_type == "timeout":

        return APITimeoutError(
            request=request,
        )

    if error_type == "rate_limit":

        response = httpx.Response(
            status_code=429,
            request=request,
        )

        return RateLimitError(
            PRIVATE_ERROR,
            response=response,
            body=None,
        )

    raise ValueError("Unknown test error type")


@pytest.mark.parametrize(
    "error_type",
    ["connection", "timeout", "rate_limit"],
)
def test_ai_provider_failure_returns_502(
    db_client,
    customer_headers,
    fake_ai,
    error_type,
):

    fake_ai.side_effect = make_provider_error(
        error_type
    )

    response = send_chat(
        db_client,
        customer_headers,
    )

    assert response.status_code == 502

    assert PRIVATE_ERROR not in response.text

    fake_ai.assert_called_once()


def test_empty_ai_response_returns_502(
    db_client,
    customer_headers,
    fake_ai,
):

    fake_ai.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=None,
                    tool_calls=None,
                )
            )
        ]
    )

    response = send_chat(
        db_client,
        customer_headers,
    )

    assert response.status_code == 502


def test_database_failure_returns_safe_error(
    db_client,
    customer_headers,
    fake_ai,
    monkeypatch,
):

    failing_function = Mock(
        side_effect=SQLAlchemyError(
            PRIVATE_ERROR
        )
    )

    monkeypatch.setattr(
        main,
        "resolve_conversation",
        failing_function,
    )

    response = send_chat(
        db_client,
        customer_headers,
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Database operation failed"
    )

    assert PRIVATE_ERROR not in response.text

    fake_ai.assert_not_called()


def test_unexpected_failure_returns_safe_error(
    db_client,
    customer_headers,
    fake_ai,
    monkeypatch,
):

    failing_function = Mock(
        side_effect=RuntimeError(
            PRIVATE_ERROR
        )
    )

    monkeypatch.setattr(
        main,
        "resolve_conversation",
        failing_function,
    )

    with TestClient(
        main.app,
        raise_server_exceptions=False,
    ) as client:

        response = send_chat(
            client,
            customer_headers,
        )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Internal server error"
    )

    assert PRIVATE_ERROR not in response.text

    fake_ai.assert_not_called()


def test_failed_ai_request_saves_no_messages(
    db_client,
    db_session,
    customer_headers,
    fake_ai,
):

    fake_ai.side_effect = make_provider_error(
        "connection"
    )

    response = send_chat(
        db_client,
        customer_headers,
    )

    assert response.status_code == 502

    messages = db_session.scalars(
        select(ConversationMessage)
    ).all()

    assert messages == []


def test_failed_request_has_request_id(
    db_client,
    customer_headers,
    fake_ai,
):

    fake_ai.side_effect = make_provider_error(
        "timeout"
    )

    response = send_chat(
        db_client,
        customer_headers,
    )

    assert response.status_code == 502

    assert response.headers.get(
        "X-Request-ID"
    )

    assert response.headers.get(
        "X-Process-Time-MS"
    ) is not None


def test_provider_failure_is_logged(
    db_client,
    customer_headers,
    fake_ai,
    monkeypatch,
):

    error_logger = Mock()

    monkeypatch.setattr(
        main.logger,
        "error",
        error_logger,
    )

    fake_ai.side_effect = make_provider_error(
        "connection"
    )

    response = send_chat(
        db_client,
        customer_headers,
    )

    assert response.status_code == 502

    error_logger.assert_called()

    logged_calls = str(
        error_logger.call_args_list
    )

    assert "AI provider request failed" in (
        logged_calls
    )

    assert PRIVATE_ERROR not in logged_calls


def test_application_recovers_after_ai_failure(
    db_client,
    customer_headers,
    fake_ai,
):

    fake_ai.side_effect = make_provider_error(
        "connection"
    )

    failed = send_chat(
        db_client,
        customer_headers,
    )

    assert failed.status_code == 502

    fake_ai.side_effect = None

    fake_ai.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="GREETING",
                    tool_calls=None,
                )
            )
        ]
    )

    successful = send_chat(
        db_client,
        customer_headers,
    )

    assert successful.status_code == 200

    assert successful.json()["response"] == (
        "How can I help you?"
    )
