from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import User

import crud

from schemas import (
    CustomerCreate,
    CustomerResponse,
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate,
    TicketCreate,
    TicketResponse
)

from authorization import (
    require_roles,
    resolve_customer_id,
    get_accessible_order
)

router = APIRouter()

# CREATE CUSTOMER
@router.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=201
)
def create_customer(
    request: CustomerCreate,
    user: User = Depends(
        require_roles("admin")
    ),
    db: Session = Depends(get_db)
):

    try:

        return crud.create_customer(
            db=db,
            name=request.name,
            email=request.email
        )

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Customer email already exists"
        )

# GET CUSTOMER
@router.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse
)
def get_customer(
    customer_id: int,
    user: User = Depends(
        require_roles("customer", "admin")
    ),
    db: Session = Depends(get_db)
):

    if user.role == "customer":

        owned_customer_id = resolve_customer_id(
            db,
            user
        )

        if customer_id != owned_customer_id:

            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

    customer = crud.get_customer(
        db,
        customer_id
    )

    if customer is None:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer

# CREATE ORDER
@router.post(
    "/orders",
    response_model=OrderResponse,
    status_code=201
)
def create_order(
    request: OrderCreate,
    user: User = Depends(
        require_roles("customer", "admin")
    ),
    db: Session = Depends(get_db)
):

    if user.role == "customer":

        owned_customer_id = resolve_customer_id(
            db,
            user
        )

        if request.customer_id != owned_customer_id:

            raise HTTPException(
                status_code=403,
                detail="Cannot create orders for another customer"
            )

    customer = crud.get_customer(
        db,
        request.customer_id
    )

    if customer is None:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return crud.create_order(
        db=db,
        customer_id=request.customer_id,
        product_name=request.product_name
    )

# GET ORDER
@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int,
    user: User = Depends(
        require_roles(
            "customer",
            "support_agent",
            "admin"
        )
    ),
    db: Session = Depends(get_db)
):

    return get_accessible_order(
        db=db,
        order_id=order_id,
        user=user
    )

# UPDATE ORDER STATUS
@router.patch(
    "/orders/{order_id}/status",
    response_model=OrderResponse
)
def update_order_status(
    order_id: int,
    request: OrderStatusUpdate,
    user: User = Depends(
        require_roles(
            "admin",
            "support_agent"
        )
    ),
    db: Session = Depends(get_db)
):

    get_accessible_order(
        db=db,
        order_id=order_id,
        user=user
    )

    order = crud.update_order_status(
        db=db,
        order_id=order_id,
        status=request.status
    )

    if order is None:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

from uuid import UUID
from fastapi import Header

from idempotency_service import (
    create_idempotent_ticket,
    IdempotencyConflict
)


# CREATE SUPPORT TICKET
@router.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=201
)
def create_ticket(
    request: TicketCreate,
    user: User = Depends(
        require_roles(
            "customer",
            "support_agent",
            "admin"
        )
    ),
    db: Session = Depends(get_db),
    idempotency_key: UUID | None = Header(
        default=None,
        alias="Idempotency-Key"
    )
):

    get_accessible_order(
        db=db,
        order_id=request.order_id,
        user=user
    )

    if idempotency_key is None:

        return crud.create_ticket(
            db=db,
            order_id=request.order_id,
            complaint=request.complaint
        )

    try:

        return create_idempotent_ticket(
            db=db,
            user_id=user.id,
            idempotency_key=str(idempotency_key),
            order_id=request.order_id,
            complaint=request.complaint
        )

    except IdempotencyConflict:

        raise HTTPException(
            status_code=409,
            detail="Idempotency key reused with different input"
        )
