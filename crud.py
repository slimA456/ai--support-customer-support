from sqlalchemy.orm import Session

from models import Customer, Order, SupportTicket

# CREATE CUSTOMER
def create_customer(db: Session, name: str, email: str):

    customer = Customer(
        name=name,
        email=email
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer

# READ CUSTOMER
def get_customer(db: Session, customer_id: int):

    return db.get(Customer, customer_id)

# CREATE ORDER
def create_order(
    db: Session,
    customer_id: int,
    product_name: str
):

    order = Order(
        customer_id=customer_id,
        product_name=product_name,
        status="pending"
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return order

# READ ORDER
def get_order(db: Session, order_id: int):

    return db.get(Order, order_id)

# UPDATE ORDER
def update_order_status(
    db: Session,
    order_id: int,
    status: str
):

    order = get_order(db, order_id)

    if order is None:
        return None

    order.status = status

    db.commit()
    db.refresh(order)

    return order

# CREATE SUPPORT TICKET
def create_ticket(
    db: Session,
    order_id: int,
    complaint: str
):

    ticket = SupportTicket(
        order_id=order_id,
        complaint=complaint,
        status="open"
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return ticket