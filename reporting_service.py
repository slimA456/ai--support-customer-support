from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models import SupportTicket


def generate_support_report(db: Session) -> dict:

    statement = (
        select(
            SupportTicket.status,
            func.count(SupportTicket.id)
        )
        .group_by(SupportTicket.status)
    )

    results = db.execute(statement).all()

    status_counts = {
        status: count
        for status, count in results
    }

    total_tickets = sum(
        status_counts.values()
    )

    return {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_tickets": total_tickets,

        "tickets_by_status": status_counts
    }
