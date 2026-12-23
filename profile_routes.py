from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from sqlalchemy.exc import IntegrityError

from database import get_db

from models import User, Customer

from ownership_models import CustomerAccount

from authorization import (
    require_roles,
    get_current_customer_id
)


router = APIRouter(
    prefix="/profile",
    tags=["Customer Profile"]
)


class ProfileCreate(BaseModel):

    name: str = Field(
        min_length=1,
        max_length=100
    )


@router.post(
    "/create",
    status_code=201
)
def create_profile(
    request: ProfileCreate,
    user: User = Depends(
        require_roles("customer")
    ),
    db: Session = Depends(get_db)
):

    existing_account = db.get(
        CustomerAccount,
        user.id
    )

    if existing_account is not None:

        raise HTTPException(
            status_code=409,
            detail="Customer profile already exists"
        )

    name = request.name.strip()

    if not name:

        raise HTTPException(
            status_code=422,
            detail="Name cannot be empty"
        )

    customer = Customer(
        name=name,
        email=user.email
    )

    try:

        db.add(customer)

        db.flush()

        account = CustomerAccount(
            user_id=user.id,
            customer_id=customer.id
        )

        db.add(account)

        db.commit()

        db.refresh(customer)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create customer profile"
        )

    return {
        "user_id": user.id,
        "customer_id": customer.id,
        "name": customer.name,
        "email": customer.email
    }


@router.get("/me")
def get_profile(
    customer_id: int = Depends(
        get_current_customer_id
    ),
    db: Session = Depends(get_db)
):

    customer = db.get(
        Customer,
        customer_id
    )

    if customer is None:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return {
        "customer_id": customer.id,
        "name": customer.name,
        "email": customer.email
    }