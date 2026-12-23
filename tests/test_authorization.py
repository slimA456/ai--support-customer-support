
import pytest

from sqlalchemy import select

from models import User, Order, SupportTicket

from crud import create_order

from security import create_access_token


TEST_PASSWORD = "TestPassword123!"


def register_account(client, email):

    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 201

    return response.json()


def login_account(client, email):

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": TEST_PASSWORD,
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def create_customer_account(client, email, name):

    user = register_account(client, email)

    headers = login_account(client, email)

    response = client.post(
        "/profile/create",
        json={"name": name},
        headers=headers,
    )

    assert response.status_code in (200, 201)

    profile = client.get(
        "/profile/me",
        headers=headers,
    )

    assert profile.status_code == 200

    return {
        "user_id": user["id"],
        "customer_id": profile.json()["customer_id"],
        "headers": headers,
    }


@pytest.fixture
def customers(db_client, db_session):

    customer_a = create_customer_account(
        db_client,
        "customer-a@example.com",
        "Customer A",
    )

    customer_b = create_customer_account(
        db_client,
        "customer-b@example.com",
        "Customer B",
    )

    order_a = create_order(
        db_session,
        customer_a["customer_id"],
        "Laptop",
    )

    order_b = create_order(
        db_session,
        customer_b["customer_id"],
        "Mobile Phone",
    )

    customer_a["order_id"] = order_a.id
    customer_b["order_id"] = order_b.id

    return {
        "a": customer_a,
        "b": customer_b,
    }


@pytest.fixture
def staff(db_client, db_session):

    accounts = {}

    for role in ("admin", "support_agent"):

        user_data = register_account(
            db_client,
            f"{role}@example.com",
        )

        user = db_session.get(
            User,
            user_data["id"],
        )

        user.role = role

        db_session.commit()

        headers = login_account(
            db_client,
            f"{role}@example.com",
        )

        accounts[role] = headers

    return accounts


# CUSTOMER OWNERSHIP TESTS


def test_customer_can_view_own_order(
    db_client,
    customers,
):

    customer = customers["a"]

    response = db_client.get(
        f"/orders/{customer['order_id']}",
        headers=customer["headers"],
    )

    assert response.status_code == 200

    assert response.json()["product_name"] == "Laptop"


def test_customer_cannot_view_another_order(
    db_client,
    customers,
):

    response = db_client.get(
        f"/orders/{customers['b']['order_id']}",
        headers=customers["a"]["headers"],
    )

    assert response.status_code == 404


def test_customer_can_view_own_customer_record(
    db_client,
    customers,
):

    customer = customers["a"]

    response = db_client.get(
        f"/customers/{customer['customer_id']}",
        headers=customer["headers"],
    )

    assert response.status_code == 200


def test_customer_cannot_view_another_customer(
    db_client,
    customers,
):

    response = db_client.get(
        f"/customers/{customers['b']['customer_id']}",
        headers=customers["a"]["headers"],
    )

    assert response.status_code == 404


def test_customer_can_create_own_order(
    db_client,
    customers,
):

    customer = customers["a"]

    response = db_client.post(
        "/orders",
        json={
            "customer_id": customer["customer_id"],
            "product_name": "Keyboard",
        },
        headers=customer["headers"],
    )

    assert response.status_code in (200, 201)

    assert response.json()["customer_id"] == (
        customer["customer_id"]
    )


def test_customer_cannot_create_order_for_another(
    db_client,
    customers,
    db_session,
):

    response = db_client.post(
        "/orders",
        json={
            "customer_id": customers["b"]["customer_id"],
            "product_name": "Unauthorized Product",
        },
        headers=customers["a"]["headers"],
    )

    assert response.status_code == 403

    orders = db_session.scalars(
        select(Order).where(
            Order.product_name == "Unauthorized Product"
        )
    ).all()

    assert orders == []


def test_customer_cannot_update_order_status(
    db_client,
    customers,
    db_session,
):

    customer = customers["a"]

    response = db_client.patch(
        f"/orders/{customer['order_id']}/status",
        json={"status": "shipped"},
        headers=customer["headers"],
    )

    assert response.status_code == 403

    db_session.expire_all()

    order = db_session.get(
        Order,
        customer["order_id"],
    )

    assert order.status == "pending"


def test_customer_can_create_own_ticket(
    db_client,
    customers,
):

    customer = customers["a"]

    response = db_client.post(
        "/tickets",
        json={
            "order_id": customer["order_id"],
            "complaint": "Screen is damaged",
        },
        headers=customer["headers"],
    )

    assert response.status_code in (200, 201)

    assert response.json()["status"] == "open"


def test_customer_cannot_create_ticket_for_another(
    db_client,
    customers,
    db_session,
):

    response = db_client.post(
        "/tickets",
        json={
            "order_id": customers["b"]["order_id"],
            "complaint": "Unauthorized complaint",
        },
        headers=customers["a"]["headers"],
    )

    assert response.status_code == 404

    tickets = db_session.scalars(
        select(SupportTicket)
    ).all()

    assert tickets == []


def test_customer_cannot_create_customer_directly(
    db_client,
    customers,
):

    response = db_client.post(
        "/customers",
        json={
            "name": "Unauthorized Customer",
            "email": "unauthorized@example.com",
        },
        headers=customers["a"]["headers"],
    )

    assert response.status_code == 403


# STAFF PERMISSION TESTS


@pytest.mark.parametrize(
    "role",
    ["admin", "support_agent"],
)
def test_staff_can_view_customer_orders(
    db_client,
    customers,
    staff,
    role,
):

    response = db_client.get(
        f"/orders/{customers['b']['order_id']}",
        headers=staff[role],
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "role",
    ["admin", "support_agent"],
)
def test_staff_can_update_order_status(
    db_client,
    customers,
    staff,
    db_session,
    role,
):

    order_id = customers["b"]["order_id"]

    response = db_client.patch(
        f"/orders/{order_id}/status",
        json={"status": "shipped"},
        headers=staff[role],
    )

    assert response.status_code == 200

    db_session.expire_all()

    order = db_session.get(Order, order_id)

    assert order.status == "shipped"


def test_admin_can_view_customer_record(
    db_client,
    customers,
    staff,
):

    response = db_client.get(
        f"/customers/{customers['a']['customer_id']}",
        headers=staff["admin"],
    )

    assert response.status_code == 200


def test_support_agent_cannot_view_customer_record(
    db_client,
    customers,
    staff,
):

    response = db_client.get(
        f"/customers/{customers['a']['customer_id']}",
        headers=staff["support_agent"],
    )

    assert response.status_code == 403


def test_admin_can_create_customer(
    db_client,
    staff,
):

    response = db_client.post(
        "/customers",
        json={
            "name": "New Customer",
            "email": "new-customer@example.com",
        },
        headers=staff["admin"],
    )

    assert response.status_code == 201


def test_support_agent_cannot_create_customer(
    db_client,
    staff,
):

    response = db_client.post(
        "/customers",
        json={
            "name": "New Customer",
            "email": "new-customer@example.com",
        },
        headers=staff["support_agent"],
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "role",
    ["admin", "support_agent"],
)
def test_staff_can_create_support_ticket(
    db_client,
    customers,
    staff,
    role,
):

    response = db_client.post(
        "/tickets",
        json={
            "order_id": customers["b"]["order_id"],
            "complaint": "Delivery issue",
        },
        headers=staff[role],
    )

    assert response.status_code in (200, 201)

    assert response.json()["status"] == "open"


# UNAUTHENTICATED ACCESS TESTS


@pytest.mark.parametrize(
    "method, path, payload",
    [
        ("GET", "/orders/1", None),
        ("GET", "/customers/1", None),
        (
            "POST",
            "/orders",
            {
                "customer_id": 1,
                "product_name": "Laptop",
            },
        ),
        (
            "PATCH",
            "/orders/1/status",
            {"status": "shipped"},
        ),
        (
            "POST",
            "/tickets",
            {
                "order_id": 1,
                "complaint": "Delivery issue",
            },
        ),
    ],
)
def test_unauthenticated_access_is_rejected(
    db_client,
    method,
    path,
    payload,
):

    response = db_client.request(
        method,
        path,
        json=payload,
    )

    assert response.status_code == 401
