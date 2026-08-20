from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role

from app.models.user import User

from app.schemas.admin_referral import (
    AdminReferralResponse,
)

from app.services.admin_referral_service import (
    get_admin_referrals,
    get_admin_referral,
)


router = APIRouter(
    prefix="/admin/referrals",
    tags=["Admin Referrals"],
)


# ============================================================
# ALL REFERRALS
# ============================================================

@router.get(
    "",
    response_model=list[AdminReferralResponse],
)
def referrals(
    referrer_id: int | None = None,
    referred_user_id: int | None = None,
    status: str | None = None,
    reward_paid: bool | None = None,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_admin_referrals(
        db=db,
        referrer_id=referrer_id,
        referred_user_id=referred_user_id,
        status=status,
        reward_paid=reward_paid,
    )


# ============================================================
# SINGLE REFERRAL
# ============================================================

@router.get(
    "/{referral_id}",
    response_model=AdminReferralResponse,
)
def referral_details(
    referral_id: int,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    referral = get_admin_referral(
        db=db,
        referral_id=referral_id,
    )

    if not referral:
        raise HTTPException(
            status_code=404,
            detail="Referral not found.",
        )

    return referral