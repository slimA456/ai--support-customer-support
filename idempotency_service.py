import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from models import SupportTicket
from idempotency_models import IdempotencyRecord


class IdempotencyConflict(Exception):

    pass


def generate_request_hash(payload: dict) -> str:

    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def create_idempotent_ticket(
    db: Session,
    user_id: int,
    idempotency_key: str,
    order_id: int,
    complaint: str
) -> dict:

    operation = "create_ticket"

    request_hash = generate_request_hash({
        "order_id": order_id,
        "complaint": complaint
    })

    try:

        statement = (
            insert(IdempotencyRecord)
            .values(
                user_id=user_id,
                operation=operation,
                idempotency_key=idempotency_key,
                request_hash=request_hash
            )
            .on_conflict_do_nothing(
                constraint="uq_idempotency_operation"
            )
            .returning(IdempotencyRecord.id)
        )

        record_id = db.execute(
            statement
        ).scalar_one_or_none()

        if record_id is None:

            existing = db.scalars(
                select(IdempotencyRecord)
                .where(
                    IdempotencyRecord.user_id == user_id,
                    IdempotencyRecord.operation == operation,
                    IdempotencyRecord.idempotency_key == idempotency_key
                )
            ).one()

            if existing.request_hash != request_hash:

                raise IdempotencyConflict(
                    "Idempotency key reused with different input"
                )

            if existing.response_data is None:

                raise RuntimeError(
                    "Idempotency response unavailable"
                )

            result = dict(existing.response_data)

            db.rollback()

            return result

        ticket = SupportTicket(
            order_id=order_id,
            complaint=complaint,
            status="open"
        )

        db.add(ticket)

        db.flush()

        result = {
            "id": ticket.id,
            "order_id": order_id,
            "complaint": complaint,
            "status": ticket.status
        }

        record = db.get(
            IdempotencyRecord,
            record_id
        )

        record.response_data = result

        db.commit()

        return result

    except Exception:

        db.rollback()

        raise
