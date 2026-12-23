from uuid import uuid4
from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import (
    PendingTicket,
    SupportTicket,
    Order
)

from authorization import get_owned_order

from conversation_service import (
    get_owned_conversation
)


APPROVAL_TTL_MINUTES = 30


def prepare_support_ticket(
    db: Session,
    conversation_id: str,
    customer_id: int,
    order_id: int,
    complaint: str
):

    get_owned_conversation(
        db,
        conversation_id,
        customer_id
    )

    get_owned_order(
        db,
        order_id,
        customer_id
    )

    complaint = complaint.strip()

    if not complaint or len(complaint) > 2000:

        return {
            "error": "Invalid complaint"
        }

    pending = PendingTicket(
        id=str(uuid4()),
        conversation_id=conversation_id,
        order_id=order_id,
        complaint=complaint,
        status="pending"
    )

    try:

        db.add(pending)

        db.commit()

        db.refresh(pending)

        return {
            "approval_id": pending.id,
            "order_id": pending.order_id,
            "complaint": pending.complaint,
            "status": "pending",
            "confirmation_required": True
        }

    except Exception:

        db.rollback()

        raise


def confirm_support_ticket(
    db: Session,
    conversation_id: str,
    customer_id: int,
    approval_id: str,
    approved: bool
):

    try:

        get_owned_conversation(
            db,
            conversation_id,
            customer_id
        )

        statement = (
            select(PendingTicket)
            .where(
                PendingTicket.id == approval_id,
                PendingTicket.conversation_id
                == conversation_id
            )
            .with_for_update()
        )

        pending = db.scalars(
            statement
        ).first()

        if pending is None:

            db.rollback()

            return {
                "error": "Approval request not found"
            }

        order_statement = (
            select(Order)
            .where(
                Order.id == pending.order_id,
                Order.customer_id == customer_id
            )
            .with_for_update()
        )

        order = db.scalars(
            order_statement
        ).first()

        if order is None:

            db.rollback()

            return {
                "error": "Order not found"
            }

        if pending.status != "pending":

            result = {
                "status": pending.status,
                "ticket_id": pending.ticket_id
            }

            db.rollback()

            return result

        expires_at = pending.created_at + timedelta(
            minutes=APPROVAL_TTL_MINUTES
        )

        if datetime.now(timezone.utc) >= expires_at:

            pending.status = "expired"

            db.commit()

            return {
                "status": "expired",
                "ticket_id": None,
                "ticket_created": False
            }

        if not approved:

            pending.status = "rejected"

            db.commit()

            return {
                "status": "rejected",
                "ticket_created": False
            }

        ticket = SupportTicket(
            order_id=pending.order_id,
            complaint=pending.complaint,
            status="open"
        )

        db.add(ticket)

        db.flush()

        pending.status = "completed"

        pending.ticket_id = ticket.id

        ticket_id = ticket.id

        db.commit()

        return {
            "status": "completed",
            "ticket_id": ticket_id,
            "ticket_created": True
        }

    except Exception:

        db.rollback()

        raise