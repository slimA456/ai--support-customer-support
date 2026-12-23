from sqlalchemy import select
from sqlalchemy.orm import Session

from models import ConversationMessage


def save_conversation(
    db: Session,
    conversation_id: str,
    user_message: str,
    assistant_message: str
):

    db.add_all([
        ConversationMessage(
            conversation_id=conversation_id,
            role="user",
            content=user_message
        ),
        ConversationMessage(
            conversation_id=conversation_id,
            role="assistant",
            content=assistant_message
        )
    ])

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise


def load_conversation(
    db: Session,
    conversation_id: str,
    limit: int = 10
):

    statement = (
        select(ConversationMessage)
        .where(
            ConversationMessage.conversation_id
            == conversation_id
        )
        .order_by(ConversationMessage.id.desc())
        .limit(limit)
    )

    records = db.scalars(statement).all()

    return [
        {
            "role": record.role,
            "content": record.content
        }
        for record in reversed(records)
    ]