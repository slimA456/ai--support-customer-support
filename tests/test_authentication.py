
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from sqlalchemy import select

from models import User

from security import (
    verify_password,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
)


TEST_EMAIL = "customer@example.com"
TEST_PASSWORD = "TestPassword123!"


@pytest.fixture
def registered_user(db_client):

    response = db_client.post(
        "/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 201

    return response.json()


@pytest.fixture
def access_token(db_client, registered_user):

    response = db_client.post(
        "/auth/login",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def test_register_customer(db_client):

    response = db_client.post(
        "/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["email"] == TEST_EMAIL
    assert data["role"] == "customer"


def test_registration_does_not_expose_password(
    registered_user
):

    assert "password" not in registered_user

    assert "password_hash" not in registered_user


def test_password_is_hashed_in_database(
    db_session,
    registered_user
):

    user = db_session.get(
        User,
        registered_user["id"]
    )

    assert user is not None

    assert user.password_hash != TEST_PASSWORD

    assert verify_password(
        TEST_PASSWORD,
        user.password_hash
    )


def test_duplicate_email_is_rejected(
    db_client,
    registered_user,
    db_session
):

    response = db_client.post(
        "/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 409

    users = db_session.scalars(
        select(User).where(
            User.email == TEST_EMAIL
        )
    ).all()

    assert len(users) == 1


def test_invalid_email_is_rejected(db_client):

    response = db_client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 422


def test_short_password_is_rejected(db_client):

    response = db_client.post(
        "/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": "123",
        }
    )

    assert response.status_code == 422


def test_registration_cannot_create_admin(
    db_client,
    db_session
):

    response = db_client.post(
        "/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "role": "admin",
        }
    )

    assert response.status_code == 201

    assert response.json()["role"] == "customer"

    user = db_session.get(
        User,
        response.json()["id"]
    )

    assert user.role == "customer"


def test_successful_login(
    db_client,
    registered_user
):

    response = db_client.post(
        "/auth/login",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["token_type"] == "bearer"

    assert decode_access_token(
        data["access_token"]
    ) == registered_user["id"]


def test_wrong_password_is_rejected(
    db_client,
    registered_user
):

    response = db_client.post(
        "/auth/login",
        json={
            "email": TEST_EMAIL,
            "password": "WrongPassword123!",
        }
    )

    assert response.status_code == 401

    assert "access_token" not in response.json()


def test_unknown_user_is_rejected(db_client):

    response = db_client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 401


def test_authenticated_profile(
    db_client,
    registered_user,
    access_token
):

    response = db_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == 200

    assert response.json() == registered_user


def test_missing_token_is_rejected(db_client):

    response = db_client.get("/auth/me")

    assert response.status_code == 401


def test_invalid_token_is_rejected(db_client):

    response = db_client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_expired_token_is_rejected(
    db_client,
    registered_user
):

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(registered_user["id"]),
        "iat": now - timedelta(minutes=60),
        "exp": now - timedelta(minutes=30),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = db_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_token_for_nonexistent_user_is_rejected(
    db_client
):

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "999999",
        "iat": now,
        "exp": now + timedelta(minutes=30),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = db_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401
