"""Auth request/response schemas."""

import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=200)
    name: str = Field(min_length=1, max_length=200)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    name: str
    avatar_url: str | None = None


class AuthOut(BaseModel):
    """Returned on sign-in. The session lives in an httpOnly cookie; the CSRF
    token is handed to the client to echo back in the `X-CSRF-Token` header on
    state-changing requests (double-submit defence)."""

    user: UserOut
    csrf_token: str
