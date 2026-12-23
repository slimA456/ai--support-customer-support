from fastapi import Depends, HTTPException

from sqlalchemy.orm import Session

from database import get_db
from models import User, Order
from ownership_models import CustomerAccount
from auth_routes import get_current_user

def require_roles(*allowed_roles):

    def check_role(
        user: User = Depends(get_current_user)
    ):

        if user.role not in allowed_roles:

            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )

        return user

    return check_role

def resolve_customer_id(
    db: Session,
    user: User
):

    account = db.get(
        CustomerAccount,
        user.id
    )

    if account is None:

        raise HTTPException(
            status_code=403,
            detail="Customer profile required"
        )

    return account.customer_id

def get_current_customer_id(
    user: User = Depends(
        require_roles("customer")
    ),
    db: Session = Depends(get_db)
):

    return resolve_customer_id(db, user)

def get_owned_order(
    db: Session,
    order_id: int,
    customer_id: int
):

    order = db.get(Order, order_id)

    if (
        order is None
        or order.customer_id != customer_id
    ):

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

def get_accessible_order(
    db: Session,
    order_id: int,
    user: User
):

    if user.role == "customer":

        customer_id = resolve_customer_id(
            db,
            user
        )

        return get_owned_order(
            db,
            order_id,
            customer_id
        )

    if user.role in (
        "admin",
        "support_agent"
    ):

        order = db.get(Order, order_id)

        if order is None:

            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        return order

    raise HTTPException(
        status_code=403,
        detail="Insufficient permissions"
    )