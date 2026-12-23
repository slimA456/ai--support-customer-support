
import os

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker

from database import Base, DATABASE_URL, get_db
from main import app

import models
import ownership_models
import conversation_models


TEST_DATABASE_NAME = "customer_support_v2_test"


@pytest.fixture(scope="session")
def test_engine():

    test_user = os.getenv("TEST_DB_USER")

    test_password = os.getenv("TEST_DB_PASSWORD")

    if test_user != "supportai_test" or not test_password:

        raise RuntimeError(
            "Dedicated test database credentials required"
        )

    test_url = DATABASE_URL.set(
        username=test_user,
        password=test_password,
        database=TEST_DATABASE_NAME
    )

    engine = create_engine(test_url)

    try:

        with engine.connect() as connection:

            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != TEST_DATABASE_NAME:
                raise RuntimeError(
                    "Unsafe database connection blocked"
                )

            database_user = connection.execute(
                text("SELECT current_user")
            ).scalar_one()

            if database_user != "supportai_test":

                raise RuntimeError(
                    "Unsafe test database user blocked"
                )

            if inspect(connection).get_table_names():
                raise RuntimeError(
                    "Test database is not empty"
                )

        yield engine

    finally:

        engine.dispose()


@pytest.fixture
def db_session(test_engine):

    with test_engine.begin() as connection:

        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if database_name != TEST_DATABASE_NAME:
            raise RuntimeError(
                "Unsafe database operation blocked"
            )

        if inspect(connection).get_table_names():
            raise RuntimeError(
                "Unexpected existing test tables"
            )

        Base.metadata.create_all(bind=connection)

    try:

        TestSession = sessionmaker(
            bind=test_engine
        )

        session = TestSession()

        try:

            yield session

        finally:

            session.rollback()
            session.close()

    finally:

        with test_engine.begin() as connection:

            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != TEST_DATABASE_NAME:
                raise RuntimeError(
                    "Unsafe cleanup blocked"
                )

            Base.metadata.drop_all(bind=connection)


@pytest.fixture
def db_client(db_session, test_engine):

    TestSession = sessionmaker(
        bind=test_engine
    )

    def override_get_db():

        session = TestSession()

        try:

            database_name = session.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != TEST_DATABASE_NAME:
                raise RuntimeError(
                    "Unsafe API database access blocked"
                )

            yield session

        finally:

            session.rollback()
            session.close()

    previous_overrides = app.dependency_overrides.copy()

    app.dependency_overrides[get_db] = override_get_db

    try:

        with TestClient(app) as client:

            yield client

    finally:

        app.dependency_overrides.clear()

        app.dependency_overrides.update(
            previous_overrides
        )


@pytest.fixture(autouse=True)
def isolate_email_automation(monkeypatch):

    def blocked_external_access(*args, **kwargs):

        raise AssertionError(
            "Unmocked external access blocked"
        )

    monkeypatch.setenv(
        "EMAIL_ENABLED",
        "false"
    )

    monkeypatch.setattr(
        "notifications.SessionLocal",
        blocked_external_access
    )

    monkeypatch.setattr(
        "email_service.smtplib.SMTP",
        blocked_external_access
    )


@pytest.fixture(autouse=True)
def isolate_rate_limiter():

    from rate_limit import rate_limiter

    rate_limiter.reset()

    try:

        yield

    finally:

        rate_limiter.reset()
