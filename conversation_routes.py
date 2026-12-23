from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from pydantic import BaseModel

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from database import get_db
from authorization import get_current_customer_id

from conversation_models import Conversation
from models import ConversationMessage, PendingTicket, Order

from conversation_service import get_owned_conversation


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)


class ConversationSummary(BaseModel):

    conversation_id: UUID

    created_at: datetime

    last_message_at: datetime


class ConversationListResponse(BaseModel):

    items: list[ConversationSummary]

    limit: int

    offset: int

    has_more: bool


class MessageResponse(BaseModel):

    id: int

    role: str

    content: str

    created_at: datetime


class MessageHistoryResponse(BaseModel):

    conversation_id: UUID

    items: list[MessageResponse]

    has_more: bool

    next_before_id: int | None


@router.get(
    "",
    response_model=ConversationListResponse
)
def list_conversations(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),

    customer_id: int = Depends(
        get_current_customer_id
    ),

    db: Session = Depends(get_db)
):

    statement = (
        select(
            Conversation.id,
            Conversation.created_at,

            func.max(
                ConversationMessage.created_at
            ).label("last_message_at")
        )

        .join(
            ConversationMessage,
            ConversationMessage.conversation_id
            == Conversation.id
        )

        .where(
            Conversation.customer_id == customer_id
        )

        .group_by(
            Conversation.id,
            Conversation.created_at
        )

        .order_by(
            func.max(
                ConversationMessage.created_at
            ).desc(),

            func.max(
                ConversationMessage.id
            ).desc(),

            Conversation.id.desc()
        )

        .offset(offset)

        .limit(limit + 1)
    )

    records = db.execute(statement).all()

    return {
        "items": [
            {
                "conversation_id": record.id,

                "created_at": record.created_at,

                "last_message_at": record.last_message_at
            }
            for record in records[:limit]
        ],

        "limit": limit,

        "offset": offset,

        "has_more": len(records) > limit
    }


@router.get(
    "/{conversation_id}/messages",
    response_model=MessageHistoryResponse
)
def get_conversation_messages(
    conversation_id: UUID,

    limit: int = Query(default=50, ge=1, le=100),

    before_id: int | None = Query(
        default=None,
        gt=0
    ),

    customer_id: int = Depends(
        get_current_customer_id
    ),

    db: Session = Depends(get_db)
):

    conversation = get_owned_conversation(
        db=db,
        conversation_id=str(conversation_id),
        customer_id=customer_id
    )

    statement = (
        select(ConversationMessage)

        .where(
            ConversationMessage.conversation_id
            == conversation.id
        )
    )

    if before_id is not None:

        statement = statement.where(
            ConversationMessage.id < before_id
        )

    statement = (
        statement

        .order_by(
            ConversationMessage.id.desc()
        )

        .limit(limit + 1)
    )

    records = db.scalars(statement).all()

    has_more = len(records) > limit

    selected = records[:limit]

    next_before_id = (
        selected[-1].id
        if has_more
        else None
    )

    return {
        "conversation_id": conversation.id,

        "items": [
            {
                "id": record.id,

                "role": record.role,

                "content": record.content,

                "created_at": record.created_at
            }

            for record in reversed(selected)
        ],

        "has_more": has_more,

        "next_before_id": next_before_id
    }


from workflows import APPROVAL_TTL_MINUTES


class ApprovalHistoryItem(BaseModel):

    approval_id: UUID

    order_id: int

    complaint: str

    status: str

    ticket_id: int | None

    created_at: datetime

    expires_at: datetime


class ApprovalHistoryResponse(BaseModel):

    items: list[ApprovalHistoryItem]

    has_more: bool

    limit: int

    offset: int


@router.get(
    "/{conversation_id}/approvals",
    response_model=ApprovalHistoryResponse
)
def get_conversation_approvals(
    conversation_id: UUID,

    limit: int = Query(default=20, ge=1, le=100),

    offset: int = Query(default=0, ge=0),

    customer_id: int = Depends(
        get_current_customer_id
    ),

    db: Session = Depends(get_db)
):

    conversation = get_owned_conversation(
        db=db,
        conversation_id=str(conversation_id),
        customer_id=customer_id
    )

    statement = (
        select(PendingTicket)

        .join(
            Order,
            Order.id == PendingTicket.order_id
        )

        .where(
            PendingTicket.conversation_id == conversation.id,
            Order.customer_id == customer_id
        )

        .order_by(
            PendingTicket.created_at.desc(),
            PendingTicket.id.desc()
        )

        .offset(offset)

        .limit(limit + 1)
    )

    records = db.scalars(statement).all()

    now = datetime.now(timezone.utc)

    items = []

    for record in records[:limit]:

        expires_at = record.created_at + timedelta(
            minutes=APPROVAL_TTL_MINUTES
        )

        status = record.status

        if status == "pending" and now >= expires_at:

            status = "expired"

        items.append({
            "approval_id": record.id,
            "order_id": record.order_id,
            "complaint": record.complaint,
            "status": status,
            "ticket_id": record.ticket_id,
            "created_at": record.created_at,
            "expires_at": expires_at
        })

    return {
        "items": items,
        "has_more": len(records) > limit,
        "limit": limit,
        "offset": offset
    }
