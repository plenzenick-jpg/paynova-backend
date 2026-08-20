from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.referral import Referral


# ============================================================
# GET ALL REFERRALS
# ============================================================

def get_admin_referrals(
    db: Session,
    referrer_id: int | None = None,
    referred_user_id: int | None = None,
    status: str | None = None,
    reward_paid: bool | None = None,
):
    statement = (
        select(Referral)
        .order_by(
            Referral.created_at.desc()
        )
    )

    # --------------------------------------------------------
    # REFERRER
    # --------------------------------------------------------

    if referrer_id is not None:
        statement = statement.where(
            Referral.referrer_id == referrer_id
        )

    # --------------------------------------------------------
    # REFERRED USER
    # --------------------------------------------------------

    if referred_user_id is not None:
        statement = statement.where(
            Referral.referred_user_id
            == referred_user_id
        )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    if status:
        statement = statement.where(
            Referral.status
            == status.upper().strip()
        )

    # --------------------------------------------------------
    # REWARD PAID
    # --------------------------------------------------------

    if reward_paid is not None:
        statement = statement.where(
            Referral.reward_paid == reward_paid
        )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET SINGLE REFERRAL
# ============================================================

def get_admin_referral(
    db: Session,
    referral_id: int,
):
    return db.scalar(
        select(Referral).where(
            Referral.id == referral_id
        )
    )