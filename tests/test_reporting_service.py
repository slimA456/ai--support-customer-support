from datetime import datetime

from models import Customer, Order, SupportTicket
from reporting_service import generate_support_report


def test_empty_support_report(db_session):

    report = generate_support_report(db_session)

    assert report["total_tickets"] == 0
    assert report["tickets_by_status"] == {}


def test_support_report_counts_tickets(db_session):

    customer = Customer(
        name="Report Customer",
        email="report@example.com"
    )

    db_session.add(customer)
    db_session.flush()

    order = Order(
        customer_id=customer.id,
        product_name="Laptop",
        status="delivered"
    )

    db_session.add(order)
    db_session.flush()

    tickets = [
        SupportTicket(
            order_id=order.id,
            complaint="Screen damaged",
            status="open"
        ),
        SupportTicket(
            order_id=order.id,
            complaint="Battery issue",
            status="open"
        ),
        SupportTicket(
            order_id=order.id,
            complaint="Keyboard issue",
            status="resolved"
        )
    ]

    db_session.add_all(tickets)
    db_session.commit()

    report = generate_support_report(db_session)

    assert report["total_tickets"] == 3

    assert report["tickets_by_status"] == {
        "open": 2,
        "resolved": 1
    }


def test_report_timestamp_is_timezone_aware(db_session):

    report = generate_support_report(db_session)

    timestamp = datetime.fromisoformat(
        report["generated_at"]
    )

    assert timestamp.utcoffset() is not None
    assert timestamp.utcoffset().total_seconds() == 0
