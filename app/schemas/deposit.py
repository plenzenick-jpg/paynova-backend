from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# =========================================================
# CREATE DEPOSIT
# =========================================================

class DepositCreateRequest(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=15,
        decimal_places=2,
    )

    payment_reference: str | None = Field(
        default=None,
        max_length=150,
    )


# =========================================================
# CONFIRM PAYMENT
# =========================================================

class DepositConfirmRequest(BaseModel):
    """
    Submitted by the user after making the bank transfer.

    This only confirms that the user claims to have paid.
    It does NOT approve the deposit or credit the wallet.
    """

    payment_reference: str = Field(
        min_length=1,
        max_length=150,
    )


# =========================================================
# DEPOSIT ACCOUNT
# =========================================================

class DepositAccountResponse(BaseModel):
    bank_name: str
    account_name: str
    account_number: str
    active: bool = True


# =========================================================
# DEPOSIT RESPONSE
# =========================================================

class DepositResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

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
    reviewed_by: int | None

    created_at: datetime
    updated_at: datetime


# =========================================================
# DEPOSIT LIST
# =========================================================

class DepositListResponse(BaseModel):
    items: list[DepositResponse]


# =========================================================
# ADMIN REVIEW
# =========================================================

class DepositReviewRequest(BaseModel):
    admin_note: str | None = Field(
        default=None,
        max_length=1000,
    )