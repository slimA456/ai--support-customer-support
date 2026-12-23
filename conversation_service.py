from uuid import uuid4

from fastapi import HTTPException

from sqlalchemy.orm import Session

from conversation_models import Conversation


def create_conversation(
    db: Session,
    customer_id: int
):

    conversation = Conversation(
        id=str(uuid4()),
        customer_id=customer_id
    )

    try:

        db.add(conversation)

        db.commit()

        db.refresh(conversation)

        return conversation

    except Exception:

        db.rollback()

        raise


def get_owned_conversation(
    db: Session,
    conversation_id: str,
    customer_id: int
):

    conversation = db.get(
        Conversation,
        conversation_id
    )

    if (
        conversation is None
        or conversation.customer_id != customer_id
    ):

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return conversation


def resolve_conversation(
    db: Session,
    customer_id: int,
    conversation_id: str | None = None
):

    if conversation_id is None:

        return create_conversation(
            db,
            customer_id
        )

    return get_owned_conversation(
        db,
        conversation_id,
        customer_id
    )