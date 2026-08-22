from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class AdminDepositApproveRequest(BaseModel):
    admin_note: str | None = Field(
        default=None,
        max_length=1000,
    )


class AdminDepositRejectRequest(BaseModel):
    reason: str = Field(
        min_length=1,
        max_length=1000,
    )


class AdminWithdrawalRejectRequest(BaseModel):
    reason: str = Field(
        min_length=1,
        max_length=1000,
    )


class AdminDepositResponse(BaseModel):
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

    reviewed_by: int | None
    reviewed_at: datetime | None

    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AdminWithdrawalResponse(BaseModel):
    id: int
    user_id: int

    withdrawal_account_id: int

    balance_type: str
    amount: Decimal

    status: str
    reference: str

    reviewed_by: int | None
    reviewed_at: datetime | None

    rejection_reason: str | None

    processed_by: int | None
    processed_at: datetime | None

    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True