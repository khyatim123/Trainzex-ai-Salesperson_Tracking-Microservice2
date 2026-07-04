from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Any


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(default="Super Admin", min_length=2)


class PasswordForgotRequest(BaseModel):
    email: EmailStr


class PasswordResetRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8)


class MPINSetupRequest(BaseModel):
    mpin: str = Field(min_length=4, max_length=6)


class MPINUpdateRequest(BaseModel):
    old_mpin: str
    new_mpin: str = Field(min_length=4, max_length=6)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    company_id: str | None = None
    role: str
    full_name: str
    email: str
    is_active: bool
    created_at: str | None = None


class MessageResponse(BaseModel):
    message: str
    reset_token: str | None = None
    user: UserOut | None = None
    data: dict[str, Any] | None = None
