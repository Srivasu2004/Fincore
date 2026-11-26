from decimal import Decimal

from pydantic import (
    BaseModel,
    EmailStr,
    Field
)


class RegisterIn(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=100
    )


class LoginIn(BaseModel):

    email: EmailStr

    password: str


class BeneficiaryIn(BaseModel):

    email: EmailStr

    nickname: str = Field(
        min_length=1,
        max_length=100
    )


class TransferIn(BaseModel):

    beneficiary_id: int

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    idempotency_key: str = Field(
        min_length=8,
        max_length=100
    )


class TopupIn(BaseModel):

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )


class DisputeIn(BaseModel):

    transfer_id: int

    reason: str = Field(
        min_length=5,
        max_length=500
    )