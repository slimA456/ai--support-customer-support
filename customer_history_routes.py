from fastapi import (
    APIRouter,
    Depends,
    Query
)

from pydantic import BaseModel

from sqlalchemy import select

from sqlalchemy.orm import Session

from database import get_db

from authorization import get_current_customer_id

from models import Order, SupportTicket

from schemas import OrderResponse, TicketResponse


router = APIRouter(
    prefix="/profile",
    tags=["Customer History"]
)


class OrderPage(BaseModel):

    items: list[OrderResponse]

    limit: int

    offset: int

    has_more: bool


class TicketPage(BaseModel):

    items: list[TicketResponse]

    limit: int

    offset: int

    has_more: bool


@router.get(
    "/orders",
    response_model=OrderPage
)
def list_customer_orders(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    q: str | None = Query(
        default=None,
        max_length=150
    ),

    status: str | None = Query(
        default=None,
        max_length=50
    ),

    customer_id: int = Depends(
        get_current_customer_id
    ),

    db: Session = Depends(get_db)
):

    statement = select(Order).where(

        Order.customer_id == customer_id
    )

    if q and q.strip():

        statement = statement.where(

            Order.product_name.icontains(
                q.strip(),
                autoescape=True
            )
        )

    if status:

        statement = statement.where(

            Order.status == status
        )

    statement = (
        statement
        .order_by(Order.id.desc())
        .offset(offset)
        .limit(limit + 1)
    )

    orders = db.scalars(statement).all()

    return {

        "items": orders[:limit],

        "limit": limit,

        "offset": offset,

        "has_more": len(orders) > limit
    }


@router.get(
    "/tickets",
    response_model=TicketPage
)
def list_customer_tickets(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    q: str | None = Query(
        default=None,
        max_length=150
    ),

    status: str | None = Query(
        default=None,
        max_length=50
    ),

    customer_id: int = Depends(
        get_current_customer_id
    ),

    db: Session = Depends(get_db)
):

    statement = (
        select(SupportTicket)
        .join(
            Order,
            SupportTicket.order_id == Order.id
        )
        .where(
            Order.customer_id == customer_id
        )
    )

    if q and q.strip():

        statement = statement.where(

            SupportTicket.complaint.icontains(
                q.strip(),
                autoescape=True
            )
        )

    if status:

        statement = statement.where(

            SupportTicket.status == status
        )

    statement = (
        statement
        .order_by(SupportTicket.id.desc())
        .offset(offset)
        .limit(limit + 1)
    )

    tickets = db.scalars(statement).all()

    return {

        "items": tickets[:limit],

        "limit": limit,

        "offset": offset,

        "has_more": len(tickets) > limit
    }
