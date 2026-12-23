from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    JSON,
    UniqueConstraint,
    func
)

from database import Base


class IdempotencyRecord(Base):

    __tablename__ = "idempotency_records"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "operation",
            "idempotency_key",
            name="uq_idempotency_operation"
        ),
    )

    id = Column(
        Integer,
        primary_key=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    operation = Column(
        String(100),
        nullable=False
    )

    idempotency_key = Column(
        String(36),
        nullable=False
    )

    request_hash = Column(
        String(64),
        nullable=False
    )

    response_data = Column(
        JSON,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
