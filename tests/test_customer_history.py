import pytest

from models import Customer, Order, SupportTicket, User

from ownership_models import CustomerAccount

from security import create_access_token


@pytest.fixture
def history_context(db_session):

    def create_account(label):

        email = f"history-{label}@example.com"

        user = User(
            email=email,
            password_hash="unused-for-token-tests",
            role="customer"
        )

        customer = Customer(
            name=f"Customer {label}",
            email=email
        )

        db_session.add_all([user, customer])

        db_session.flush()

        db_session.add(
            CustomerAccount(
                user_id=user.id,
                customer_id=customer.id
            )
        )

        return user, customer

    user_a, customer_a = create_account("a")
    user_b, customer_b = create_account("b")

    order_a = Order(
        customer_id=customer_a.id,
        product_name="Laptop A",
        status="delivered"
    )

    second_order_a = Order(
        customer_id=customer_a.id,
        product_name="Keyboard A",
        status="pending"
    )

    order_b = Order(
        customer_id=customer_b.id,
        product_name="Laptop B",
        status="delivered"
    )

    db_session.add_all([
        order_a,
        second_order_a,
        order_b
    ])

    db_session.flush()

    ticket_a = SupportTicket(
        order_id=order_a.id,
        complaint="Screen damaged",
        status="open"
    )

    ticket_b = SupportTicket(
        order_id=order_b.id,
        complaint="Screen damaged",
        status="open"
    )

    db_session.add_all([
        ticket_a,
        ticket_b
    ])

    db_session.flush()

    result = {

        "headers_a": {
            "Authorization":
                f"Bearer {create_access_token(user_a.id)}"
        },

        "headers_b": {
            "Authorization":
                f"Bearer {create_access_token(user_b.id)}"
        },

        "orders_a": {
            order_a.id,
            second_order_a.id
        },

        "order_b": order_b.id,

        "ticket_a": ticket_a.id,

        "ticket_b": ticket_b.id
    }

    db_session.commit()

    return result


def test_customer_orders_are_isolated(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/orders",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert {
        item["id"] for item in items
    } == history_context["orders_a"]


def test_other_customer_orders_are_isolated(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/orders",
        headers=history_context["headers_b"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["id"] == history_context["order_b"]


def test_customer_tickets_are_isolated(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/tickets",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["id"] == history_context["ticket_a"]


def test_other_customer_tickets_are_isolated(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/tickets",
        headers=history_context["headers_b"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["id"] == history_context["ticket_b"]


def test_order_pagination(
    db_client,
    history_context
):

    first = db_client.get(
        "/profile/orders?limit=1&offset=0",
        headers=history_context["headers_a"]
    )

    second = db_client.get(
        "/profile/orders?limit=1&offset=1",
        headers=history_context["headers_a"]
    )

    assert first.status_code == 200

    assert second.status_code == 200

    first_data = first.json()

    second_data = second.json()

    assert len(first_data["items"]) == 1

    assert len(second_data["items"]) == 1

    assert first_data["has_more"] is True

    assert second_data["has_more"] is False

    assert (
        first_data["items"][0]["id"]
        != second_data["items"][0]["id"]
    )


def test_order_search_respects_ownership(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/orders?q=laptop",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["product_name"] == "Laptop A"


def test_ticket_search_respects_ownership(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/tickets?q=screen",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["id"] == history_context["ticket_a"]


def test_order_status_filter(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/orders?status=pending",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["product_name"] == "Keyboard A"


@pytest.mark.parametrize(
    "endpoint",
    [
        "/profile/orders",
        "/profile/tickets"
    ]
)
def test_history_requires_authentication(
    db_client,
    endpoint
):

    response = db_client.get(endpoint)

    assert response.status_code == 401


@pytest.mark.parametrize(
    "query",
    [
        "limit=0",
        "limit=101",
        "offset=-1"
    ]
)
def test_invalid_pagination_is_rejected(
    db_client,
    history_context,
    query
):

    response = db_client.get(
        f"/profile/orders?{query}",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 422


def test_empty_search_result(
    db_client,
    history_context
):

    response = db_client.get(
        "/profile/orders?q=nonexistent",
        headers=history_context["headers_a"]
    )

    assert response.status_code == 200

    assert response.json()["items"] == []

    assert response.json()["has_more"] is False
