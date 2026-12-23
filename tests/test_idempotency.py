from uuid import uuid4
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor

import pytest

from sqlalchemy import select, func, text
from sqlalchemy.orm import sessionmaker

from models import Customer, Order, User, SupportTicket
from idempotency_models import IdempotencyRecord
from idempotency_service import create_idempotent_ticket

from test_approvals import approval_context


def count_records(db, model):

    return db.scalar(
        select(func.count()).select_from(model)
    )


def post_ticket(
    client,
    context,
    key,
    complaint="Damaged screen",
    headers=None
):

    if headers is None:

        headers = context["customer_a"]["headers"]

    request_headers = dict(headers)

    request_headers["Idempotency-Key"] = key

    return client.post(
        "/tickets",
        json={
            "order_id": context["order_id"],
            "complaint": complaint
        },
        headers=request_headers
    )


@pytest.fixture
def idempotency_context(db_session):

    customer = Customer(
        name="Idempotency Customer",
        email="idempotency@example.com"
    )

    user_a = User(
        email="admin-a@example.com",
        password_hash="unused-test-hash",
        role="admin"
    )

    user_b = User(
        email="admin-b@example.com",
        password_hash="unused-test-hash",
        role="admin"
    )

    db_session.add_all([
        customer,
        user_a,
        user_b
    ])

    db_session.flush()

    order = Order(
        customer_id=customer.id,
        product_name="Laptop",
        status="delivered"
    )

    db_session.add(order)

    db_session.flush()

    context = {
        "user_a": user_a.id,
        "user_b": user_b.id,
        "order_id": order.id,
        "key": str(uuid4())
    }

    db_session.commit()

    return context


def execute_ticket(db, context, user_id=None):

    if user_id is None:

        user_id = context["user_a"]

    return create_idempotent_ticket(
        db=db,
        user_id=user_id,
        idempotency_key=context["key"],
        order_id=context["order_id"],
        complaint="Damaged laptop"
    )


def test_repeated_request_replays_ticket(
    db_client,
    db_session,
    approval_context
):

    key = str(uuid4())

    first = post_ticket(
        db_client,
        approval_context,
        key
    )

    second = post_ticket(
        db_client,
        approval_context,
        key
    )

    assert first.status_code == 201
    assert second.status_code == 201

    assert first.json() == second.json()

    assert count_records(
        db_session, SupportTicket
    ) == 1

    assert count_records(
        db_session, IdempotencyRecord
    ) == 1


def test_conflicting_request_returns_409(
    db_client,
    db_session,
    approval_context
):

    key = str(uuid4())

    first = post_ticket(
        db_client,
        approval_context,
        key,
        complaint="Screen damaged"
    )

    second = post_ticket(
        db_client,
        approval_context,
        key,
        complaint="Battery damaged"
    )

    assert first.status_code == 201
    assert second.status_code == 409

    assert count_records(
        db_session, SupportTicket
    ) == 1

    assert count_records(
        db_session, IdempotencyRecord
    ) == 1


def test_unauthorized_customer_cannot_replay_ticket(
    db_client,
    db_session,
    approval_context
):

    key = str(uuid4())

    first = post_ticket(
        db_client,
        approval_context,
        key
    )

    assert first.status_code == 201

    second = post_ticket(
        db_client,
        approval_context,
        key,
        headers=approval_context["customer_b"]["headers"]
    )

    assert second.status_code == 404

    assert count_records(
        db_session, SupportTicket
    ) == 1

    assert count_records(
        db_session, IdempotencyRecord
    ) == 1


def test_invalid_idempotency_key(
    db_client,
    db_session,
    approval_context
):

    response = post_ticket(
        db_client,
        approval_context,
        "invalid-uuid"
    )

    assert response.status_code == 422

    assert count_records(
        db_session, SupportTicket
    ) == 0

    assert count_records(
        db_session, IdempotencyRecord
    ) == 0


def test_different_keys_create_independent_tickets(
    db_client,
    db_session,
    approval_context
):

    first = post_ticket(
        db_client,
        approval_context,
        str(uuid4())
    )

    second = post_ticket(
        db_client,
        approval_context,
        str(uuid4())
    )

    assert first.status_code == 201
    assert second.status_code == 201

    assert first.json()["id"] != second.json()["id"]

    assert count_records(
        db_session, SupportTicket
    ) == 2

    assert count_records(
        db_session, IdempotencyRecord
    ) == 2


def test_idempotency_keys_are_scoped_to_users(
    db_session,
    idempotency_context
):

    first = execute_ticket(
        db_session,
        idempotency_context,
        user_id=idempotency_context["user_a"]
    )

    second = execute_ticket(
        db_session,
        idempotency_context,
        user_id=idempotency_context["user_b"]
    )

    assert first["id"] != second["id"]

    assert count_records(
        db_session, SupportTicket
    ) == 2

    assert count_records(
        db_session, IdempotencyRecord
    ) == 2


def test_idempotency_persists_across_sessions(
    db_session,
    test_engine,
    idempotency_context
):

    TestSession = sessionmaker(bind=test_engine)

    with TestSession() as first_session:

        first = execute_ticket(
            first_session,
            idempotency_context
        )

    with TestSession() as second_session:

        second = execute_ticket(
            second_session,
            idempotency_context
        )

    assert first == second

    assert count_records(
        db_session, SupportTicket
    ) == 1

    assert count_records(
        db_session, IdempotencyRecord
    ) == 1


def test_concurrent_requests_create_one_ticket(
    db_session,
    test_engine,
    idempotency_context
):

    TestSession = sessionmaker(bind=test_engine)

    barrier = Barrier(2)

    def worker():

        with TestSession() as session:

            session.execute(
                text("SET LOCAL statement_timeout = '10s'")
            )

            barrier.wait(timeout=10)

            return execute_ticket(
                session,
                idempotency_context
            )

    with ThreadPoolExecutor(max_workers=2) as executor:

        first_future = executor.submit(worker)
        second_future = executor.submit(worker)

        first = first_future.result(timeout=30)
        second = second_future.result(timeout=30)

    assert first == second

    assert count_records(
        db_session, SupportTicket
    ) == 1

    assert count_records(
        db_session, IdempotencyRecord
    ) == 1


def test_failed_transaction_rolls_back_idempotency(
    db_session,
    test_engine,
    idempotency_context,
    monkeypatch
):

    TestSession = sessionmaker(bind=test_engine)

    with TestSession() as session:

        def failing_commit():

            raise RuntimeError(
                "Simulated commit failure"
            )

        with monkeypatch.context() as patch:

            patch.setattr(
                session,
                "commit",
                failing_commit
            )

            with pytest.raises(
                RuntimeError,
                match="Simulated commit failure"
            ):

                execute_ticket(
                    session,
                    idempotency_context
                )

    assert count_records(
        db_session, SupportTicket
    ) == 0

    assert count_records(
        db_session, IdempotencyRecord
    ) == 0

    with TestSession() as session:

        result = execute_ticket(
            session,
            idempotency_context
        )

    assert result["status"] == "open"

    assert count_records(
        db_session, SupportTicket
    ) == 1

    assert count_records(
        db_session, IdempotencyRecord
    ) == 1
