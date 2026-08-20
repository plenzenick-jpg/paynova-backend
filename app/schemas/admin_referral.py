from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class AdminReferralResponse(BaseModel):
    id: int

    referrer_id: int

    referred_user_id: int

    referral_code: str

    status: str

    reward_amount: Decimal

    reward_paid: bool

    qualifying_purchase_id: int | None

    qualifying_amount: Decimal | None

    reward_transaction_reference: str | None

    created_at: datetime

    qualified_at: datetime | None

    rewarded_at: datetime | None