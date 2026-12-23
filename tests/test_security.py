
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from jwt import (
    ExpiredSignatureError,
    InvalidSignatureError,
    InvalidTokenError,
)

from security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM,
)


# PASSWORD SECURITY TESTS


def test_password_is_hashed():

    password = "TestPassword123!"

    hashed_password = hash_password(password)

    assert hashed_password != password

    assert hashed_password.startswith("$argon2")


def test_correct_password_is_accepted():

    password = "TestPassword123!"

    hashed_password = hash_password(password)

    assert verify_password(
        password,
        hashed_password
    ) is True


def test_wrong_password_is_rejected():

    hashed_password = hash_password(
        "TestPassword123!"
    )

    assert verify_password(
        "WrongPassword123!",
        hashed_password
    ) is False


def test_same_password_has_different_hashes():

    password = "TestPassword123!"

    first_hash = hash_password(password)

    second_hash = hash_password(password)

    assert first_hash != second_hash

    assert verify_password(password, first_hash)

    assert verify_password(password, second_hash)


# JWT SECURITY TESTS


def test_access_token_creation():

    token = create_access_token(user_id=42)

    assert isinstance(token, str)

    assert len(token.split(".")) == 3


@pytest.mark.parametrize(
    "user_id",
    [1, 42, 999]
)
def test_valid_token_returns_user_id(user_id):

    token = create_access_token(user_id)

    decoded_user_id = decode_access_token(token)

    assert decoded_user_id == user_id


def test_token_contains_required_claims():

    token = create_access_token(user_id=42)

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert payload["sub"] == "42"

    assert "iat" in payload

    assert "exp" in payload

    assert payload["exp"] > payload["iat"]


def test_expired_token_is_rejected():

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "42",
        "iat": now - timedelta(minutes=60),
        "exp": now - timedelta(minutes=30),
    }

    expired_token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    with pytest.raises(ExpiredSignatureError):

        decode_access_token(expired_token)


def test_invalid_signature_is_rejected():

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "42",
        "iat": now,
        "exp": now + timedelta(minutes=30),
    }

    wrong_key = SECRET_KEY + "-different-test-key"

    invalid_token = jwt.encode(
        payload,
        wrong_key,
        algorithm=ALGORITHM
    )

    with pytest.raises(InvalidSignatureError):

        decode_access_token(invalid_token)


def test_malformed_token_is_rejected():

    with pytest.raises(InvalidTokenError):

        decode_access_token("invalid-token")


@pytest.mark.parametrize(
    "user_id",
    [0, -1]
)
def test_invalid_user_id_is_rejected(user_id):

    token = create_access_token(user_id)

    with pytest.raises(ValueError):

        decode_access_token(token)


def test_token_without_expiration_is_rejected():

    payload = {
        "sub": "42",
        "iat": datetime.now(timezone.utc),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    with pytest.raises(InvalidTokenError):

        decode_access_token(token)
