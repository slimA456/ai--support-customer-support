
from unittest.mock import Mock

import pytest

from fastapi import HTTPException

from agent import execute_tool, format_tool_response
from tools import TOOL_REGISTRY


CONVERSATION_ID = "test-conversation"
CUSTOMER_ID = 10


@pytest.fixture
def fake_db():

    return Mock()


@pytest.fixture
def mocked_order_tool(monkeypatch):

    tool = Mock(
        return_value={
            "order_id": 5,
            "product_name": "Laptop",
            "status": "shipped",
        }
    )

    monkeypatch.setitem(
        TOOL_REGISTRY,
        "get_order_status",
        tool,
    )

    return tool


def test_approved_tool_execution(
    fake_db,
    mocked_order_tool,
):

    result = execute_tool(
        function_name="get_order_status",
        arguments={"order_id": 5},
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["order_id"] == 5

    assert result["status"] == "shipped"

    mocked_order_tool.assert_called_once_with(
        db=fake_db,
        order_id=5,
        customer_id=CUSTOMER_ID,
    )


@pytest.mark.parametrize(
    "tool_name",
    [
        "delete_database",
        "process_refund",
        "cancel_order",
        "approve_ticket",
        "execute_sql",
    ],
)
def test_unapproved_tools_are_blocked(
    fake_db,
    tool_name,
):

    result = execute_tool(
        function_name=tool_name,
        arguments={"order_id": 5},
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["error"] == "Tool not approved"


@pytest.mark.parametrize(
    "arguments",
    [
        {"order_id": 0},
        {"order_id": -1},
        {"order_id": "5"},
        {"order_id": True},
        {"order_id": 5.5},
        {"order_id": None},
    ],
)
def test_invalid_order_ids_are_blocked(
    fake_db,
    mocked_order_tool,
    arguments,
):

    result = execute_tool(
        function_name="get_order_status",
        arguments=arguments,
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["error"] == "Invalid order ID"

    mocked_order_tool.assert_not_called()


@pytest.mark.parametrize(
    "arguments",
    [
        {},
        {"order_id": 5, "customer_id": 99},
        {"order_id": 5, "role": "admin"},
        {"order_id": 5, "unexpected": "value"},
    ],
)
def test_unexpected_arguments_are_blocked(
    fake_db,
    mocked_order_tool,
    arguments,
):

    result = execute_tool(
        function_name="get_order_status",
        arguments=arguments,
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["error"] == (
        "Unexpected tool arguments"
    )

    mocked_order_tool.assert_not_called()


@pytest.mark.parametrize(
    "arguments",
    [
        None,
        [],
        "order_id=5",
    ],
)
def test_invalid_argument_structure(
    fake_db,
    mocked_order_tool,
    arguments,
):

    result = execute_tool(
        function_name="get_order_status",
        arguments=arguments,
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["error"] == "Invalid arguments"

    mocked_order_tool.assert_not_called()


@pytest.mark.parametrize(
    "status_code",
    [403, 404],
)
def test_tool_access_denial_is_handled(
    fake_db,
    mocked_order_tool,
    status_code,
):

    mocked_order_tool.side_effect = HTTPException(
        status_code=status_code,
        detail="Restricted resource",
    )

    result = execute_tool(
        function_name="get_order_status",
        arguments={"order_id": 5},
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["error"] == (
        "Resource not found or access denied"
    )


def test_prepare_ticket_tool_execution(
    fake_db,
    monkeypatch,
):

    ticket_tool = Mock(
        return_value={
            "approval_id": "test-approval",
            "order_id": 5,
            "complaint": "Damaged screen",
            "status": "pending",
            "confirmation_required": True,
        }
    )

    monkeypatch.setitem(
        TOOL_REGISTRY,
        "prepare_support_ticket",
        ticket_tool,
    )

    result = execute_tool(
        function_name="prepare_support_ticket",
        arguments={
            "order_id": 5,
            "complaint": "Damaged screen",
        },
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["status"] == "pending"

    assert result["confirmation_required"] is True

    ticket_tool.assert_called_once_with(
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
        order_id=5,
        complaint="Damaged screen",
    )


@pytest.mark.parametrize(
    "complaint",
    [
        "",
        "   ",
        None,
        123,
        "a" * 2001,
    ],
)
def test_invalid_complaints_are_blocked(
    fake_db,
    monkeypatch,
    complaint,
):

    ticket_tool = Mock()

    monkeypatch.setitem(
        TOOL_REGISTRY,
        "prepare_support_ticket",
        ticket_tool,
    )

    result = execute_tool(
        function_name="prepare_support_ticket",
        arguments={
            "order_id": 5,
            "complaint": complaint,
        },
        db=fake_db,
        conversation_id=CONVERSATION_ID,
        customer_id=CUSTOMER_ID,
    )

    assert result["error"] == "Invalid complaint"

    ticket_tool.assert_not_called()


def test_order_status_response_format():

    result = format_tool_response(
        "get_order_status",
        {
            "order_id": 5,
            "product_name": "Laptop",
            "status": "shipped",
        },
    )

    assert "5" in result

    assert "Laptop" in result

    assert "shipped" in result


def test_error_response_format():

    result = format_tool_response(
        "get_order_status",
        {"error": "Resource not found"},
    )

    assert result == "Resource not found"


def test_ticket_response_requires_confirmation():

    result = format_tool_response(
        "prepare_support_ticket",
        {"status": "pending"},
    )

    assert "confirm" in result.lower()


def test_cancellation_response_does_not_claim_action():

    result = format_tool_response(
        "check_cancellation_eligibility",
        {
            "order_id": 5,
            "eligible_for_cancellation": True,
        },
    )

    assert "eligible" in result.lower()

    assert "No cancellation has been performed" in result
