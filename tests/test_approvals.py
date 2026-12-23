
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from models import PendingTicket, SupportTicket

from crud import create_order
from conversation_service import create_conversation

from workflows import (
    prepare_support_ticket,
    confirm_support_ticket,
)


TEST_PASSWORD = "TestPassword123!"


def create_account(client, email, name):

    registration = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": TEST_PASSWORD,
        },
    )

    assert registration.status_code == 201

    login = client.post(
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

    profile = client.post(
        "/profile/create",
        json={"name": name},
        headers=headers,
    )

    assert profile.status_code in (200, 201)

    profile = client.get(
        "/profile/me",
        headers=headers,
    )

    assert profile.status_code == 200

    return {
        "customer_id": profile.json()["customer_id"],
        "headers": headers,
    }


@pytest.fixture
def approval_context(db_client, db_session):

    customer_a = create_account(
        db_client,
        "approval-a@example.com",
        "Customer A",
    )

    customer_b = create_account(
        db_client,
        "approval-b@example.com",
        "Customer B",
    )

    order = create_order(
        db_session,
        customer_a["customer_id"],
        "Laptop",
    )

    conversation = create_conversation(
        db_session,
        customer_a["customer_id"],
    )

    order_id = order.id
    conversation_id = conversation.id

    pending = prepare_support_ticket(
        db=db_session,
        conversation_id=conversation_id,
        customer_id=customer_a["customer_id"],
        order_id=order_id,
        complaint="Damaged screen",
    )

    assert pending["status"] == "pending"

    db_session.rollback()

    return {
        "customer_a": customer_a,
        "customer_b": customer_b,
        "order_id": order_id,
        "conversation_id": conversation_id,
        "approval_id": pending["approval_id"],
    }


def confirm_request(
    client,
    context,
    approved=True,
    headers=None,
):

    if headers is None:

        headers = context["customer_a"]["headers"]

    return client.post(
        "/approvals/confirm",
        json={
            "conversation_id": context["conversation_id"],
            "approval_id": context["approval_id"],
            "approved": approved,
        },
        headers=headers,
    )


def get_pending(db, context):

    db.expire_all()

    return db.get(
        PendingTicket,
        context["approval_id"],
    )


def get_tickets(db):

    db.expire_all()

    return db.scalars(
        select(SupportTicket)
    ).all()


def test_pending_approval_has_no_ticket(
    db_session,
    approval_context,
):

    pending = get_pending(
        db_session,
        approval_context,
    )

    assert pending.status == "pending"

    assert pending.ticket_id is None

    assert get_tickets(db_session) == []


def test_approval_creates_ticket(
    db_client,
    db_session,
    approval_context,
):

    response = confirm_request(
        db_client,
        approval_context,
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "completed"

    assert result["ticket_created"] is True

    pending = get_pending(
        db_session,
        approval_context,
    )

    tickets = get_tickets(db_session)

    assert len(tickets) == 1

    assert tickets[0].id == result["ticket_id"]

    assert tickets[0].order_id == (
        approval_context["order_id"]
    )

    assert tickets[0].complaint == "Damaged screen"

    assert tickets[0].status == "open"

    assert pending.status == "completed"

    assert pending.ticket_id == tickets[0].id


def test_rejection_creates_no_ticket(
    db_client,
    db_session,
    approval_context,
):

    response = confirm_request(
        db_client,
        approval_context,
        approved=False,
    )

    assert response.status_code == 200

    assert response.json()["status"] == "rejected"

    assert response.json()["ticket_created"] is False

    pending = get_pending(
        db_session,
        approval_context,
    )

    assert pending.status == "rejected"

    assert pending.ticket_id is None

    assert get_tickets(db_session) == []


def test_repeated_approval_creates_only_one_ticket(
    db_client,
    db_session,
    approval_context,
):

    first = confirm_request(
        db_client,
        approval_context,
    )

    second = confirm_request(
        db_client,
        approval_context,
    )

    assert first.status_code == 200

    assert second.status_code == 200

    assert second.json()["status"] == "completed"

    assert first.json()["ticket_id"] == (
        second.json()["ticket_id"]
    )

    assert len(get_tickets(db_session)) == 1


def test_rejected_approval_cannot_be_reopened(
    db_client,
    db_session,
    approval_context,
):

    rejected = confirm_request(
        db_client,
        approval_context,
        approved=False,
    )

    assert rejected.status_code == 200

    approved = confirm_request(
        db_client,
        approval_context,
        approved=True,
    )

    assert approved.status_code == 200

    assert approved.json()["status"] == "rejected"

    assert get_tickets(db_session) == []


def test_completed_approval_cannot_be_reversed(
    db_client,
    db_session,
    approval_context,
):

    approved = confirm_request(
        db_client,
        approval_context,
    )

    assert approved.status_code == 200

    rejected = confirm_request(
        db_client,
        approval_context,
        approved=False,
    )

    assert rejected.status_code == 200

    assert rejected.json()["status"] == "completed"

    assert len(get_tickets(db_session)) == 1


def test_another_customer_cannot_approve(
    db_client,
    db_session,
    approval_context,
):

    response = confirm_request(
        db_client,
        approval_context,
        headers=approval_context["customer_b"]["headers"],
    )

    assert response.status_code == 404

    pending = get_pending(
        db_session,
        approval_context,
    )

    assert pending.status == "pending"

    assert get_tickets(db_session) == []


def test_unauthenticated_approval_is_blocked(
    db_client,
    db_session,
    approval_context,
):

    response = confirm_request(
        db_client,
        approval_context,
        headers={},
    )

    assert response.status_code == 401

    assert get_tickets(db_session) == []


def test_unknown_approval_is_rejected(
    db_client,
    db_session,
    approval_context,
):

    context = {
        **approval_context,
        "approval_id": str(uuid4()),
    }

    response = confirm_request(
        db_client,
        context,
    )

    assert response.status_code == 404

    assert get_tickets(db_session) == []


def test_approval_cannot_use_wrong_conversation(
    db_client,
    db_session,
    approval_context,
):

    conversation = create_conversation(
        db_session,
        approval_context["customer_a"]["customer_id"],
    )

    context = {
        **approval_context,
        "conversation_id": conversation.id,
    }

    db_session.rollback()

    response = confirm_request(
        db_client,
        context,
    )

    assert response.status_code == 404

    assert get_tickets(db_session) == []


@pytest.mark.parametrize(
    "approved",
    ["true", 1, None],
)
def test_approval_requires_real_boolean(
    db_client,
    db_session,
    approval_context,
    approved,
):

    response = confirm_request(
        db_client,
        approval_context,
        approved=approved,
    )

    assert response.status_code == 422

    pending = get_pending(
        db_session,
        approval_context,
    )

    assert pending.status == "pending"

    assert get_tickets(db_session) == []


def test_concurrent_approvals_create_one_ticket(
    db_session,
    test_engine,
    approval_context,
):

    TestSession = sessionmaker(
        bind=test_engine
    )

    barrier = Barrier(2, timeout=10)

    customer_id = (
        approval_context["customer_a"]["customer_id"]
    )

    conversation_id = (
        approval_context["conversation_id"]
    )

    approval_id = approval_context["approval_id"]

    db_session.rollback()

    def worker():

        with TestSession() as session:

            barrier.wait()

            return confirm_support_ticket(
                db=session,
                conversation_id=conversation_id,
                customer_id=customer_id,
                approval_id=approval_id,
                approved=True,
            )

    with ThreadPoolExecutor(max_workers=2) as executor:

        first_future = executor.submit(worker)

        second_future = executor.submit(worker)

        first = first_future.result(timeout=20)

        second = second_future.result(timeout=20)

    assert first["status"] == "completed"

    assert second["status"] == "completed"

    assert first["ticket_id"] == second["ticket_id"]

    assert sum(
        result.get("ticket_created") is True
        for result in (first, second)
    ) == 1

    tickets = get_tickets(db_session)

    assert len(tickets) == 1

    pending = get_pending(
        db_session,
        approval_context,
    )

    assert pending.status == "completed"

    assert pending.ticket_id == tickets[0].id


def test_failed_transaction_rolls_back(
    db_session,
    test_engine,
    approval_context,
    monkeypatch,
):

    TestSession = sessionmaker(
        bind=test_engine
    )

    with TestSession() as session:

        def failing_commit():

            raise RuntimeError(
                "Simulated transaction failure"
            )

        monkeypatch.setattr(
            session,
            "commit",
            failing_commit,
        )

        with pytest.raises(
            RuntimeError,
            match="Simulated transaction failure",
        ):

            confirm_support_ticket(
                db=session,
                conversation_id=(
                    approval_context["conversation_id"]
                ),
                customer_id=(
                    approval_context["customer_a"]["customer_id"]
                ),
                approval_id=(
                    approval_context["approval_id"]
                ),
                approved=True,
            )

    pending = get_pending(
        db_session,
        approval_context,
    )

    assert pending.status == "pending"

    assert pending.ticket_id is None

    assert get_tickets(db_session) == []


@pytest.mark.parametrize(
    "approved",
    [True, False]
)
def test_expired_approval_creates_no_ticket(
    db_client,
    db_session,
    approval_context,
    approved
):

    from datetime import datetime, timedelta, timezone

    pending = get_pending(
        db_session,
        approval_context
    )

    pending.created_at = (
        datetime.now(timezone.utc)
        - timedelta(minutes=31)
    )

    db_session.commit()

    response = confirm_request(
        db_client,
        approval_context,
        approved=approved
    )

    assert response.status_code == 410

    assert "expired" in response.json()["detail"]

    pending = get_pending(
        db_session,
        approval_context
    )

    assert pending.status == "expired"

    assert pending.ticket_id is None

    assert get_tickets(db_session) == []

    repeated_response = confirm_request(
        db_client,
        approval_context,
        approved=approved
    )

    assert repeated_response.status_code == 410

    assert get_tickets(db_session) == []


def test_completed_approval_remains_completed_after_expiry(
    db_client,
    db_session,
    approval_context
):

    from datetime import datetime, timedelta, timezone

    first_response = confirm_request(
        db_client,
        approval_context
    )

    assert first_response.status_code == 200

    original_ticket_id = (
        first_response.json()["ticket_id"]
    )

    pending = get_pending(
        db_session,
        approval_context
    )

    pending.created_at = (
        datetime.now(timezone.utc)
        - timedelta(minutes=31)
    )

    db_session.commit()

    repeated_response = confirm_request(
        db_client,
        approval_context
    )

    assert repeated_response.status_code == 200

    result = repeated_response.json()

    assert result["status"] == "completed"

    assert result["ticket_id"] == original_ticket_id

    assert len(get_tickets(db_session)) == 1
