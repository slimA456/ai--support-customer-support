from sqlalchemy import (
    Column,
    String,
    Integer,
    ForeignKey,
    DateTime,
    func
)

from database import Base


class Conversation(Base):

    __tablename__ = "conversations"

    id = Column(
        String(36),
        primary_key=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )