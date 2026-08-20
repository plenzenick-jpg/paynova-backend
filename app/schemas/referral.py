from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class ReferralCodeResponse(BaseModel):
    referral_code: str
    referral_link: str


class ReferralSummaryResponse(BaseModel):
    total_referrals: int
    pending_referrals: int
    qualified_referrals: int
    rewarded_referrals: int
    total_rewards: Decimal


class ReferralResponse(BaseModel):
    id: int
    referred_user_id: int
    referral_code: str
    status: str
    reward_amount: Decimal
    reward_paid: bool
    qualifying_amount: Decimal | None = None
    qualified_at: datetime | None = None
    rewarded_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True