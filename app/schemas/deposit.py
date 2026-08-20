from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


# ============================================================
# DEPOSIT ACCOUNT
# ============================================================

class DepositAccountResponse(BaseModel):
    bank_name: str
    account_name: str
    account_number: str


# ============================================================
# CREATE DEPOSIT
# ============================================================

class DepositCreateRequest(BaseModel):
    amount: Decimal = Field(
        ...,
        gt=700,
        description="Deposit amount. Minimum ₦700.",
    )


# ============================================================
# CONFIRM PAYMENT
# ============================================================

class DepositConfirmRequest(BaseModel):
    payment_reference: str = Field(
        ...,
        min_length=1,
        max_length=150,
    )


# ============================================================
# DEPOSIT RESPONSE
# ============================================================

class DepositResponse(BaseModel):
    id: int
    user_id: int

    amount: Decimal

    status: str
    reference: str

    payment_reference: str | None

    bank_name: str
    account_name: str
    account_number: str

    admin_note: str | None

    reviewed_at: datetime | None

    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
    }

class DepositReviewRequest(BaseModel):
    admin_note: str | None = None