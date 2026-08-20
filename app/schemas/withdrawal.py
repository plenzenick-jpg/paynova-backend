from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field

# ============================================================
# BALANCE TYPE
# ============================================================

class BalanceType(str, Enum):
    MAIN = "MAIN"
    TASK = "TASK"
    INVESTMENT = "INVESTMENT"


# ============================================================
# CREATE WITHDRAWAL
# ============================================================

class WithdrawalCreateRequest(BaseModel):
    amount: Decimal = Field(
        ...,
        ge=Decimal("7500.00"),
        decimal_places=2,
        description="Withdrawal amount. Minimum ₦7,500.",
    )

    balance_type: BalanceType = Field(
        default=BalanceType.MAIN,
        description="Balance to withdraw from.",
    )


# ============================================================
# WITHDRAWAL RESPONSE
# ============================================================

class WithdrawalResponse(BaseModel):
    id: int
    user_id: int
    withdrawal_account_id: int

    balance_type: BalanceType

    amount: Decimal

    status: str
    reference: str

    reviewed_by: int | None = None
    reviewed_at: datetime | None = None

    rejection_reason: str | None = None

    created_at: datetime
    updated_at: datetime

    processed_at: datetime | None = None

    model_config = {
        "from_attributes": True,
    }


# ============================================================
# ADMIN REVIEW
# ============================================================

class WithdrawalReviewRequest(BaseModel):
    rejection_reason: str | None = None


# ============================================================
# ADMIN PROCESSING
# ============================================================

class WithdrawalProcessRequest(BaseModel):
    admin_note: str | None = None

class WithdrawalAccountResponse(BaseModel):
    bank_name: str
    account_name: str
    account_number: str
    bank_code: str | None = None
    is_active: bool
    is_verified: bool

    model_config = {
        "from_attributes": True,
    }