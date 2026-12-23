from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.modules.users.schemas import UserOut


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    user: UserOut
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"


class TokenRequest(BaseModel) : 
    refresh : str
    

class RefreshResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"