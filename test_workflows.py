from uuid import uuid4
from sqlalchemy import text

from database import SessionLocal

from workflows import (
    prepare_support_ticket,
    confirm_support_ticket
)


db = SessionLocal()

try:

    database_name = db.execute(
        text("SELECT current_database()")
    ).scalar()

    if database_name != "customer_support_v2":
        raise RuntimeError("Incorrect database selected")

    conversation_id = str(uuid4())

    # TEST 1: Prepare a ticket
    pending = prepare_support_ticket(
        db,
        conversation_id,
        1,
        "My laptop has not arrived"
    )

    print("Prepared:", pending)

    assert pending["status"] == "pending"

    approval_id = pending["approval_id"]

    # TEST 2: Approve the ticket
    result = confirm_support_ticket(
        db,
        conversation_id,
        approval_id,
        True
    )

    print("Confirmed:", result)

    assert result["status"] == "completed"

    # TEST 3: Repeat the confirmation
    duplicate = confirm_support_ticket(
        db,
        conversation_id,
        approval_id,
        True
    )

    print("Repeated confirmation:", duplicate)

    assert duplicate["ticket_id"] == result["ticket_id"]

    # TEST 4: Reject a different ticket
    another = prepare_support_ticket(
        db,
        conversation_id,
        1,
        "Test complaint for rejection"
    )

    rejected = confirm_support_ticket(
        db,
        conversation_id,
        another["approval_id"],
        False
    )

    print("Rejected:", rejected)

    assert rejected["status"] == "rejected"

    # TEST 5: Invalid conversation
    invalid = confirm_support_ticket(
        db,
        str(uuid4()),
        approval_id,
        True
    )

    assert "error" in invalid

    print("Invalid conversation blocked")

    print("ALL WORKFLOW TESTS PASSED")

finally:

    db.close()