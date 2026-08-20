from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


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

    model_config = {
        "from_attributes": True
    }


class WithdrawalRejectRequest(BaseModel):
    reason: str = Field(
        ...,
        min_length=1,
        max_length=500,
    )