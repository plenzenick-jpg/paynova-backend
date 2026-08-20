from datetime import datetime

from pydantic import BaseModel, Field


# ============================================================
# CREATE / UPDATE
# ============================================================

class WithdrawalAccountCreate(BaseModel):
    account_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
    )

    account_number: str = Field(
        ...,
        min_length=6,
        max_length=50,
    )

    bank_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
    )

    bank_code: str | None = Field(
        default=None,
        max_length=20,
    )


class WithdrawalAccountUpdate(BaseModel):
    account_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    account_number: str | None = Field(
        default=None,
        min_length=6,
        max_length=50,
    )

    bank_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    bank_code: str | None = Field(
        default=None,
        max_length=20,
    )


# ============================================================
# RESPONSE
# ============================================================

class WithdrawalAccountResponse(BaseModel):
    id: int
    account_name: str
    account_number: str
    bank_name: str
    bank_code: str | None
    is_verified: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }