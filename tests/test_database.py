
from sqlalchemy import text, select, inspect

from models import Customer

from crud import (
    create_customer,
    get_customer,
    create_order,
    get_order,
    update_order_status,
    create_ticket,
)


def test_correct_database(db_session):

    database_name = db_session.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert database_name == "customer_support_v2_test"


def test_required_tables_exist(db_session):

    tables = inspect(
        db_session.get_bind()
    ).get_table_names()

    expected_tables = {
        "customers",
        "orders",
        "support_tickets",
        "conversation_messages",
        "pending_tickets",
        "users",
        "customer_accounts",
        "conversations",
    }

    assert expected_tables.issubset(set(tables))


def test_create_customer(db_session):

    customer = create_customer(
        db=db_session,
        name="Test Customer",
        email="test@example.com"
    )

    assert customer.id is not None
    assert customer.name == "Test Customer"
    assert customer.email == "test@example.com"


def test_retrieve_customer(db_session):

    customer = create_customer(
        db=db_session,
        name="Alice",
        email="alice@example.com"
    )

    retrieved = get_customer(
        db_session,
        customer.id
    )

    assert retrieved.id == customer.id
    assert retrieved.name == "Alice"


def test_create_order(db_session):

    customer = create_customer(
        db_session,
        "Test Customer",
        "order@example.com"
    )

    order = create_order(
        db_session,
        customer.id,
        "Laptop"
    )

    assert order.id is not None
    assert order.customer_id == customer.id
    assert order.product_name == "Laptop"
    assert order.status == "pending"


def test_retrieve_order(db_session):

    customer = create_customer(
        db_session,
        "Test Customer",
        "retrieve@example.com"
    )

    order = create_order(
        db_session,
        customer.id,
        "Mobile Phone"
    )

    retrieved = get_order(
        db_session,
        order.id
    )

    assert retrieved.id == order.id
    assert retrieved.product_name == "Mobile Phone"


def test_update_order_status(db_session):

    customer = create_customer(
        db_session,
        "Test Customer",
        "status@example.com"
    )

    order = create_order(
        db_session,
        customer.id,
        "Television"
    )

    updated = update_order_status(
        db_session,
        order.id,
        "shipped"
    )

    assert updated.status == "shipped"


def test_create_support_ticket(db_session):

    customer = create_customer(
        db_session,
        "Test Customer",
        "ticket@example.com"
    )

    order = create_order(
        db_session,
        customer.id,
        "Laptop"
    )

    ticket = create_ticket(
        db_session,
        order.id,
        "Screen is damaged"
    )

    assert ticket.id is not None
    assert ticket.order_id == order.id
    assert ticket.complaint == "Screen is damaged"
    assert ticket.status == "open"


def test_nonexistent_customer(db_session):

    customer = get_customer(
        db_session,
        999999
    )

    assert customer is None


def test_nonexistent_order(db_session):

    order = get_order(
        db_session,
        999999
    )

    assert order is None


def test_database_isolation(db_session):

    customers = db_session.scalars(
        select(Customer)
    ).all()

    assert customers == []
