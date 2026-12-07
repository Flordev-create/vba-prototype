from pydantic import BaseModel, EmailStr, ConfigDict, Field

from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class GroupCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)


class GroupResponse(BaseModel):
    id: int
    name: str
    description: str | None
    created_by_id: int

    model_config = ConfigDict(from_attributes=True)

class GroupMemberCreate(BaseModel):
    email: EmailStr


class GroupMemberResponse(BaseModel):
    user_id: int
    full_name: str
    email: EmailStr
    role: str
    joined_at: datetime