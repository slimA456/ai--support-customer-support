from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class CustomerCreate(BaseModel):

    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=150)


class CustomerResponse(CustomerCreate):

    model_config = ConfigDict(from_attributes=True)

    id: int


class OrderCreate(BaseModel):

    customer_id: int = Field(gt=0)
    product_name: str = Field(min_length=1, max_length=150)


class OrderResponse(OrderCreate):

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str


class OrderStatusUpdate(BaseModel):

    status: Literal[
        "pending",
        "processing",
        "shipped",
        "delivered",
        "cancelled"
    ]


class TicketCreate(BaseModel):

    order_id: int = Field(gt=0)
    complaint: str = Field(min_length=1, max_length=2000)


class TicketResponse(TicketCreate):

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str