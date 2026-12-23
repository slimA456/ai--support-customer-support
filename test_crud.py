from uuid import uuid4
from sqlalchemy import text

from database import SessionLocal

from crud import (
    create_customer,
    create_order,
    get_order,
    update_order_status,
    create_ticket
)

db = SessionLocal()

try:

    database_name = db.execute(
        text("SELECT current_database()")
    ).scalar()

    if database_name != "customer_support_v2":
        raise RuntimeError("Incorrect database selected")

    # Create customer
    customer = create_customer(
        db,
        "John Doe",
        f"john-{uuid4().hex[:8]}@example.com"
    )

    print("Customer created:", customer.id)

    # Create order
    order = create_order(
        db,
        customer.id,
        "Laptop"
    )

    print("Order created:", order.id)

    # Retrieve order
    result = get_order(db, order.id)

    print("Product:", result.product_name)
    print("Order status:", result.status)

    # Update order
    updated_order = update_order_status(
        db,
        order.id,
        "shipped"
    )

    print("Updated status:", updated_order.status)

    # Create support ticket
    ticket = create_ticket(
        db,
        order.id,
        "My laptop has not arrived"
    )

    print("Ticket created:", ticket.id)
    print("Ticket status:", ticket.status)

except Exception:

    db.rollback()
    raise

finally:

    db.close()