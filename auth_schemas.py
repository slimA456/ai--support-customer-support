from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):

    email: EmailStr = Field(max_length=150)

    password: str = Field(
        min_length=12,
        max_length=128
    )


class UserLogin(BaseModel):

    email: EmailStr = Field(max_length=150)

    password: str = Field(
        min_length=1,
        max_length=128
    )


class UserResponse(BaseModel):

    id: int
    email: str
    role: str


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"