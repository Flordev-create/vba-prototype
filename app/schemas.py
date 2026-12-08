from decimal import Decimal
from datetime import datetime, date
from typing import Literal

from pydantic import BaseModel, EmailStr, ConfigDict, Field

from pydantic import BeforeValidator
from typing import Annotated

def validate_money_precision(value):
    amount = Decimal(str(value))

    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount cannot have more than two decimal places.")

    return amount


MoneyAmount = Annotated[
    Decimal,
    BeforeValidator(validate_money_precision)
]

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

class ContributionCreate(BaseModel):
    amount: MoneyAmount = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    payment_source: Literal[
        "airtel_money",
        "mtn_momo",
        "bank"
    ]

    transaction_reference: str = Field(
        min_length=4,
        max_length=100
    )

    payment_date: date


class ContributionCreated(BaseModel):
    id: int
    group_id: int
    user_id: int
    amount: MoneyAmount
    payment_source: str
    transaction_reference: str
    payment_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)


class ContributionVerify(BaseModel):
    amount: MoneyAmount = Field(
    gt=0,
    max_digits=12,
    decimal_places=2,

    )

    transaction_reference: str = Field(
        min_length=4,
        max_length=100
    )


class ContributionResponse(BaseModel):
    id: int
    group_id: int
    user_id: int
    amount: MoneyAmount
    payment_source: str
    payment_date: date
    status: str
    verified_by_id: int | None
    rejection_reason: str | None
    created_at: datetime
    verified_at: datetime | None

    model_config = ConfigDict(from_attributes=True)