from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from jwt import InvalidTokenError

from database import get_db
from rate_limit import enforce_login_limit
from models import User

from auth_schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse
)

from security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

bearer_scheme = HTTPBearer(auto_error=False)

DUMMY_HASH = hash_password(
    "DummyPasswordForTimingOnly!"
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register(
    request: UserRegister,
    db: Session = Depends(get_db)
):

    email = request.email.lower()

    user = User(
        email=email,
        password_hash=hash_password(
            request.password
        ),
        role="customer"
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "id": user.id,
        "email": user.email,
        "role": user.role
    }


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    request: UserLogin,
    db: Session = Depends(get_db)
):

    enforce_login_limit(request.email)

    statement = select(User).where(
        User.email == request.email.lower()
    )

    user = db.scalars(statement).first()

    stored_hash = (
        user.password_hash
        if user is not None
        else DUMMY_HASH
    )

    valid_password = verify_password(
        request.password,
        stored_hash
    )

    if user is None or not valid_password:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None
        = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):

    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or missing access token",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )

    if credentials is None:
        raise unauthorized

    try:
        user_id = decode_access_token(
            credentials.credentials
        )

    except (InvalidTokenError, ValueError, TypeError):
        raise unauthorized

    user = db.get(User, user_id)

    if user is None:
        raise unauthorized

    return user


@router.get(
    "/me",
    response_model=UserResponse
)
def get_profile(
    user: User = Depends(get_current_user)
):

    return {
        "id": user.id,
        "email": user.email,
        "role": user.role
    }