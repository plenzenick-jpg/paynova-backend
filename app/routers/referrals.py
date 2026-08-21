from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.referral import (
    ReferralCodeResponse,
    ReferralResponse,
    ReferralSummaryResponse,
)

from app.services.referral_service import (
    get_or_create_referral_code,
    get_referral_summary,
    get_user_referrals,
)


router = APIRouter(
    prefix="/referrals",
    tags=["Referrals"],
)


# ============================================================
# GET MY REFERRAL CODE
# ============================================================

@router.get(
    "/code",
    response_model=ReferralCodeResponse,
)
def get_my_referral_code(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    referral_code = get_or_create_referral_code(
        db=db,
        user=current_user,
    )

    referral_link = (
        f"{settings.frontend_url.rstrip('/')}"
        f"/register?ref={referral_code}"
    )

    return {
        "referral_code": referral_code,
        "referral_link": referral_link,
    }


# ============================================================
# GET REFERRAL SUMMARY
# ============================================================

@router.get(
    "/summary",
    response_model=ReferralSummaryResponse,
)
def get_my_referral_summary(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_referral_summary(
        db=db,
        user_id=current_user.id,
    )


# ============================================================
# GET MY REFERRALS
# ============================================================

@router.get(
    "",
    response_model=list[ReferralResponse],
)
def get_my_referrals(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_user_referrals(
        db=db,
        user_id=current_user.id,
    )