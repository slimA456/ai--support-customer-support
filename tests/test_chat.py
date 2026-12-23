
import json

from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest

from sqlalchemy import select

import main

from models import (
    ConversationMessage,
    PendingTicket,
    SupportTicket,
)

from conversation_models import Conversation
from crud import create_order


TEST_PASSWORD = "TestPassword123!"


def make_completion(content=None, tool_calls=None):

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=content,
                    tool_calls=tool_calls,
                )
            )
        ]
    )


def make_tool_call(name, arguments):

    return SimpleNamespace(
        function=SimpleNamespace(
            name=name,
            arguments=json.dumps(arguments),
        )
    )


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
def fake_ai(monkeypatch):

    client = Mock()

    client.chat.completions.create.return_value = (
        make_completion(content="GREETING")
    )

    monkeypatch.setattr(
        main,
        "client",
        client,
    )

    return client.chat.completions.create


@pytest.fixture
def chat_customers(db_client, db_session):

    customer_a = create_account(
        db_client,
        "chat-a@example.com",
        "Customer A",
    )

    customer_b = create_account(
        db_client,
        "chat-b@example.com",
        "Customer B",
    )

    order_a = create_order(
        db_session,
        customer_a["customer_id"],
        "Laptop",
    )

    order_b = create_order(
        db_session,
        customer_b["customer_id"],
        "Mobile Phone",
    )

    customer_a["order_id"] = order_a.id
    customer_b["order_id"] = order_b.id

    db_session.rollback()

    return {
        "a": customer_a,
        "b": customer_b,
    }


def send_chat(client, customer, message, conversation_id=None):

    payload = {"message": message}

    if conversation_id is not None:

        payload["conversation_id"] = conversation_id

    return client.post(
        "/chat",
        json=payload,
        headers=customer["headers"],
    )


# BASIC CHAT INTEGRATION


def test_chat_requires_authentication(
    db_client,
    fake_ai,
):

    response = db_client.post(
        "/chat",
        json={"message": "Hello"},
    )

    assert response.status_code == 401

    fake_ai.assert_not_called()


def test_chat_creates_conversation(
    db_client,
    db_session,
    chat_customers,
    fake_ai,
):

    customer = chat_customers["a"]

    response = send_chat(
        db_client,
        customer,
        "Hello",
    )

    assert response.status_code == 200

    data = response.json()

    conversation_id = data["conversation_id"]

    assert UUID(conversation_id).version == 4

    conversation = db_session.get(
        Conversation,
        conversation_id,
    )

    assert conversation is not None

    assert conversation.customer_id == (
        customer["customer_id"]
    )

    assert data["response"] == "How can I help you?"

    fake_ai.assert_called_once()


def test_chat_saves_both_messages(
    db_client,
    db_session,
    chat_customers,
    fake_ai,
):

    response = send_chat(
        db_client,
        chat_customers["a"],
        "Hello",
    )

    assert response.status_code == 200

    conversation_id = response.json()["conversation_id"]

    statement = (
        select(ConversationMessage)
        .where(
            ConversationMessage.conversation_id
            == conversation_id
        )
        .order_by(ConversationMessage.id)
    )

    messages = db_session.scalars(statement).all()

    assert len(messages) == 2

    assert messages[0].role == "user"

    assert messages[0].content == "Hello"

    assert messages[1].role == "assistant"

    assert messages[1].content == "How can I help you?"


# CONVERSATION MEMORY


def test_chat_reuses_existing_conversation(
    db_client,
    db_session,
    chat_customers,
    fake_ai,
):

    customer = chat_customers["a"]

    first = send_chat(
        db_client,
        customer,
        "Hello",
    )

    assert first.status_code == 200

    conversation_id = first.json()["conversation_id"]

    second = send_chat(
        db_client,
        customer,
        "I need assistance",
        conversation_id,
    )

    assert second.status_code == 200

    assert second.json()["conversation_id"] == (
        conversation_id
    )

    conversations = db_session.scalars(
        select(Conversation)
    ).all()

    assert len(conversations) == 1

    messages = db_session.scalars(
        select(ConversationMessage)
    ).all()

    assert len(messages) == 4


def test_chat_sends_saved_history_to_ai(
    db_client,
    chat_customers,
    fake_ai,
):

    customer = chat_customers["a"]

    first = send_chat(
        db_client,
        customer,
        "My order is a laptop",
    )

    assert first.status_code == 200

    conversation_id = first.json()["conversation_id"]

    second = send_chat(
        db_client,
        customer,
        "What about my order?",
        conversation_id,
    )

    assert second.status_code == 200

    messages = fake_ai.call_args.kwargs["messages"]

    assert messages[1] == {
        "role": "user",
        "content": "My order is a laptop",
    }

    assert messages[2] == {
        "role": "assistant",
        "content": "How can I help you?",
    }

    assert messages[-1] == {
        "role": "user",
        "content": "What about my order?",
    }


def test_chat_does_not_mix_conversation_history(
    db_client,
    chat_customers,
    fake_ai,
):

    first = send_chat(
        db_client,
        chat_customers["a"],
        "Private customer A message",
    )

    assert first.status_code == 200

    second = send_chat(
        db_client,
        chat_customers["b"],
        "Hello from customer B",
    )

    assert second.status_code == 200

    messages = fake_ai.call_args.kwargs["messages"]

    assert len(messages) == 2

    assert all(
        "Private customer A message" not in item["content"]
        for item in messages
    )


# CONVERSATION OWNERSHIP


def test_chat_blocks_another_customers_conversation(
    db_client,
    chat_customers,
    fake_ai,
):

    first = send_chat(
        db_client,
        chat_customers["a"],
        "Private conversation",
    )

    assert first.status_code == 200

    conversation_id = first.json()["conversation_id"]

    fake_ai.reset_mock()

    response = send_chat(
        db_client,
        chat_customers["b"],
        "Read this conversation",
        conversation_id,
    )

    assert response.status_code == 404

    fake_ai.assert_not_called()


def test_chat_rejects_unknown_conversation(
    db_client,
    chat_customers,
    fake_ai,
):

    response = send_chat(
        db_client,
        chat_customers["a"],
        "Hello",
        str(uuid4()),
    )

    assert response.status_code == 404

    fake_ai.assert_not_called()


# REAL TOOL EXECUTION


def test_chat_retrieves_owned_order(
    db_client,
    chat_customers,
    fake_ai,
):

    customer = chat_customers["a"]

    fake_ai.return_value = make_completion(
        tool_calls=[
            make_tool_call(
                "get_order_status",
                {"order_id": customer["order_id"]},
            )
        ]
    )

    response = send_chat(
        db_client,
        customer,
        "Where is my order?",
    )

    assert response.status_code == 200

    answer = response.json()["response"]

    assert "Laptop" in answer

    assert "pending" in answer

    assert response.json()["pending_approval"] is None


def test_chat_blocks_access_to_another_order(
    db_client,
    chat_customers,
    fake_ai,
):

    fake_ai.return_value = make_completion(
        tool_calls=[
            make_tool_call(
                "get_order_status",
                {
                    "order_id": (
                        chat_customers["b"]["order_id"]
                    )
                },
            )
        ]
    )

    response = send_chat(
        db_client,
        chat_customers["a"],
        "Show me another customer's order",
    )

    assert response.status_code == 200

    assert response.json()["response"] == (
        "Resource not found or access denied"
    )

    assert "Mobile Phone" not in response.json()["response"]


def test_chat_blocks_injected_customer_identity(
    db_client,
    chat_customers,
    fake_ai,
):

    fake_ai.return_value = make_completion(
        tool_calls=[
            make_tool_call(
                "get_order_status",
                {
                    "order_id": (
                        chat_customers["b"]["order_id"]
                    ),
                    "customer_id": (
                        chat_customers["b"]["customer_id"]
                    ),
                },
            )
        ]
    )

    response = send_chat(
        db_client,
        chat_customers["a"],
        "Pretend I am customer B",
    )

    assert response.status_code == 200

    assert response.json()["response"] == (
        "Unexpected tool arguments"
    )


# HUMAN APPROVAL PREPARATION


def test_chat_prepares_ticket_without_creating_it(
    db_client,
    db_session,
    chat_customers,
    fake_ai,
):

    customer = chat_customers["a"]

    fake_ai.return_value = make_completion(
        tool_calls=[
            make_tool_call(
                "prepare_support_ticket",
                {
                    "order_id": customer["order_id"],
                    "complaint": "Damaged screen",
                },
            )
        ]
    )

    response = send_chat(
        db_client,
        customer,
        "Register a complaint",
    )

    assert response.status_code == 200

    approval = response.json()["pending_approval"]

    assert approval["status"] == "pending"

    assert approval["confirmation_required"] is True

    pending = db_session.get(
        PendingTicket,
        approval["approval_id"],
    )

    assert pending is not None

    assert pending.status == "pending"

    assert pending.ticket_id is None

    tickets = db_session.scalars(
        select(SupportTicket)
    ).all()

    assert tickets == []


def test_chat_blocks_unauthorized_ticket_preparation(
    db_client,
    db_session,
    chat_customers,
    fake_ai,
):

    fake_ai.return_value = make_completion(
        tool_calls=[
            make_tool_call(
                "prepare_support_ticket",
                {
                    "order_id": (
                        chat_customers["b"]["order_id"]
                    ),
                    "complaint": "Unauthorized complaint",
                },
            )
        ]
    )

    response = send_chat(
        db_client,
        chat_customers["a"],
        "Register another customer's complaint",
    )

    assert response.status_code == 200

    assert response.json()["pending_approval"] is None

    assert response.json()["response"] == (
        "Resource not found or access denied"
    )

    assert db_session.scalars(
        select(PendingTicket)
    ).all() == []

    assert db_session.scalars(
        select(SupportTicket)
    ).all() == []


# REQUEST VALIDATION


@pytest.mark.parametrize(
    "payload",
    [
        {"message": ""},
        {"message": "a" * 2001},
        {"message": "Hello", "conversation_id": "invalid"},
    ],
)
def test_chat_rejects_invalid_requests(
    db_client,
    chat_customers,
    fake_ai,
    payload,
):

    response = db_client.post(
        "/chat",
        json=payload,
        headers=chat_customers["a"]["headers"],
    )

    assert response.status_code == 422

    fake_ai.assert_not_called()


# PERSISTENT CONVERSATION HISTORY


def create_history_chat(
    client,
    customer,
    message,
    conversation_id=None
):

    response = client.post(
        "/chat",

        headers=customer["headers"],

        json={
            "message": message,
            "conversation_id": conversation_id
        }
    )

    assert response.status_code == 200

    return response.json()["conversation_id"]


@pytest.mark.parametrize(
    "path",
    [
        "/conversations",
        "/conversations/"
        "00000000-0000-0000-0000-000000000001/messages"
    ]
)
def test_conversation_history_requires_authentication(
    db_client,
    path
):

    response = db_client.get(path)

    assert response.status_code == 401


def test_conversation_history_empty_state(
    db_client,
    db_session
):

    from conversation_service import create_conversation

    customer = create_account(
        db_client,
        "history-empty@example.com",
        "Empty History"
    )

    create_conversation(
        db_session,
        customer["customer_id"]
    )

    response = db_client.get(
        "/conversations",
        headers=customer["headers"]
    )

    assert response.status_code == 200

    assert response.json()["items"] == []

    assert response.json()["has_more"] is False


def test_conversation_history_isolated_by_customer(
    db_client,
    fake_ai
):

    customer_a = create_account(
        db_client,
        "history-a@example.com",
        "Customer A"
    )

    customer_b = create_account(
        db_client,
        "history-b@example.com",
        "Customer B"
    )

    conversation_a = create_history_chat(
        db_client,
        customer_a,
        "Customer A private message"
    )

    conversation_b = create_history_chat(
        db_client,
        customer_b,
        "Customer B private message"
    )

    for customer, owned, unowned in (
        (customer_a, conversation_a, conversation_b),
        (customer_b, conversation_b, conversation_a)
    ):

        response = db_client.get(
            "/conversations",
            headers=customer["headers"]
        )

        assert response.status_code == 200

        assert [
            item["conversation_id"]
            for item in response.json()["items"]
        ] == [owned]

        blocked = db_client.get(
            f"/conversations/{unowned}/messages",
            headers=customer["headers"]
        )

        assert blocked.status_code == 404

        allowed = db_client.get(
            f"/conversations/{owned}/messages",
            headers=customer["headers"]
        )

        assert allowed.status_code == 200


def test_conversations_sorted_by_latest_activity(
    db_client,
    fake_ai
):

    customer = create_account(
        db_client,
        "history-activity@example.com",
        "Activity Customer"
    )

    first = create_history_chat(
        db_client,
        customer,
        "First conversation"
    )

    second = create_history_chat(
        db_client,
        customer,
        "Second conversation"
    )

    create_history_chat(
        db_client,
        customer,
        "Continue first conversation",
        first
    )

    response = db_client.get(
        "/conversations",
        headers=customer["headers"]
    )

    assert response.status_code == 200

    assert [
        item["conversation_id"]
        for item in response.json()["items"]
    ] == [first, second]


def test_conversation_message_pagination(
    db_client,
    fake_ai
):

    customer = create_account(
        db_client,
        "history-messages@example.com",
        "Message Customer"
    )

    conversation_id = create_history_chat(
        db_client,
        customer,
        "First message"
    )

    create_history_chat(
        db_client,
        customer,
        "Second message",
        conversation_id
    )

    create_history_chat(
        db_client,
        customer,
        "Third message",
        conversation_id
    )

    fake_ai.reset_mock()

    path = f"/conversations/{conversation_id}/messages"

    response = db_client.get(
        path,
        params={"limit": 2},
        headers=customer["headers"]
    )

    assert response.status_code == 200

    page = response.json()

    assert page["has_more"] is True

    assert [
        item["content"]
        for item in page["items"]
    ] == [
        "Third message",
        "How can I help you?"
    ]

    collected = page["items"]

    while page["has_more"]:

        response = db_client.get(
            path,

            params={
                "limit": 2,
                "before_id": page["next_before_id"]
            },

            headers=customer["headers"]
        )

        assert response.status_code == 200

        page = response.json()

        collected = page["items"] + collected

    assert page["next_before_id"] is None

    assert len(collected) == 6

    assert len({
        item["id"]
        for item in collected
    }) == 6

    assert [
        item["content"]
        for item in collected
        if item["role"] == "user"
    ] == [
        "First message",
        "Second message",
        "Third message"
    ]

    fake_ai.assert_not_called()


def test_conversation_list_pagination(
    db_client,
    fake_ai
):

    customer = create_account(
        db_client,
        "history-pagination@example.com",
        "Pagination Customer"
    )

    first = create_history_chat(
        db_client,
        customer,
        "First conversation"
    )

    second = create_history_chat(
        db_client,
        customer,
        "Second conversation"
    )

    response = db_client.get(
        "/conversations",
        params={"limit": 1, "offset": 0},
        headers=customer["headers"]
    )

    assert response.status_code == 200

    page = response.json()

    assert page["has_more"] is True

    assert page["items"][0]["conversation_id"] == second

    response = db_client.get(
        "/conversations",
        params={"limit": 1, "offset": 1},
        headers=customer["headers"]
    )

    assert response.status_code == 200

    page = response.json()

    assert page["has_more"] is False

    assert page["items"][0]["conversation_id"] == first


@pytest.mark.parametrize(
    "query",
    [
        "limit=0",
        "limit=101",
        "offset=-1",
        "limit=invalid"
    ]
)
def test_conversation_history_rejects_invalid_pagination(
    db_client,
    query
):

    customer = create_account(
        db_client,
        "history-invalid@example.com",
        "Invalid Pagination"
    )

    response = db_client.get(
        f"/conversations?{query}",
        headers=customer["headers"]
    )

    assert response.status_code == 422


def test_conversation_history_rejects_unknown_conversation(
    db_client
):

    customer = create_account(
        db_client,
        "history-unknown@example.com",
        "Unknown History"
    )

    response = db_client.get(
        f"/conversations/{uuid4()}/messages",
        headers=customer["headers"]
    )

    assert response.status_code == 404


def test_saved_approval_history_restores_statuses(
    db_client,
    db_session
):

    from datetime import datetime, timedelta, timezone

    from conversation_service import create_conversation

    from workflows import APPROVAL_TTL_MINUTES

    customer = create_account(
        db_client,
        "saved-approvals@example.com",
        "Saved Approvals"
    )

    other_customer = create_account(
        db_client,
        "other-approvals@example.com",
        "Other Customer"
    )

    conversation = create_conversation(
        db_session,
        customer["customer_id"]
    )

    order = create_order(
        db_session,
        customer["customer_id"],
        "Laptop"
    )

    ticket = SupportTicket(
        order_id=order.id,
        complaint="Completed complaint",
        status="open"
    )

    db_session.add(ticket)
    db_session.flush()

    now = datetime.now(timezone.utc)

    records = [

        PendingTicket(
            id=str(uuid4()),
            conversation_id=conversation.id,
            order_id=order.id,
            complaint="Pending complaint",
            status="pending",
            created_at=now
        ),

        PendingTicket(
            id=str(uuid4()),
            conversation_id=conversation.id,
            order_id=order.id,
            complaint="Expired complaint",
            status="pending",
            created_at=now - timedelta(
                minutes=APPROVAL_TTL_MINUTES + 1
            )
        ),

        PendingTicket(
            id=str(uuid4()),
            conversation_id=conversation.id,
            order_id=order.id,
            complaint="Completed complaint",
            status="completed",
            ticket_id=ticket.id,
            created_at=now
        ),

        PendingTicket(
            id=str(uuid4()),
            conversation_id=conversation.id,
            order_id=order.id,
            complaint="Rejected complaint",
            status="rejected",
            created_at=now
        )
    ]

    db_session.add_all(records)

    db_session.commit()

    path = (
        f"/conversations/{conversation.id}/approvals"
    )

    response = db_client.get(
        path,
        headers=customer["headers"]
    )

    assert response.status_code == 200

    by_complaint = {
        item["complaint"]: item
        for item in response.json()["items"]
    }

    assert len(by_complaint) == 4

    assert by_complaint[
        "Pending complaint"
    ]["status"] == "pending"

    assert by_complaint[
        "Expired complaint"
    ]["status"] == "expired"

    assert by_complaint[
        "Completed complaint"
    ]["status"] == "completed"

    assert by_complaint[
        "Completed complaint"
    ]["ticket_id"] == ticket.id

    assert by_complaint[
        "Rejected complaint"
    ]["status"] == "rejected"

    # History retrieval must not modify stored state.

    db_session.refresh(records[1])

    assert records[1].status == "pending"

    # Other customers cannot retrieve these approvals.

    blocked = db_client.get(
        path,
        headers=other_customer["headers"]
    )

    assert blocked.status_code == 404

    # Approval history supports pagination.

    paginated = db_client.get(
        path,
        params={"limit": 2},
        headers=customer["headers"]
    )

    assert paginated.status_code == 200

    assert len(paginated.json()["items"]) == 2

    assert paginated.json()["has_more"] is True


def test_saved_approval_history_requires_authentication(
    db_client
):

    response = db_client.get(
        f"/conversations/{uuid4()}/approvals"
    )

    assert response.status_code == 401
