import secrets
import string
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.referral import Referral
from app.models.user import User
from app.models.user_task_access import UserTaskAccess
from app.services.wallet_service import credit_wallet
from app.services.notification_service import (
    create_notification,
)

# ============================================================
# REFERRAL SETTINGS
# ============================================================

REFERRAL_CODE_LENGTH = 8

REFERRAL_REWARD = Decimal("500.00")

QUALIFYING_TASK_ACCESS_PRICE = Decimal("750.00")


# ============================================================
# GENERATE REFERRAL CODE
# ============================================================

def generate_referral_code(
    db: Session,
) -> str:

    characters = (
        string.ascii_uppercase
        + string.digits
    )

    while True:

        code = "".join(
            secrets.choice(characters)
            for _ in range(
                REFERRAL_CODE_LENGTH
            )
        )

        existing_user = db.scalar(
            select(User).where(
                User.referral_code == code
            )
        )

        if not existing_user:
            return code


# ============================================================
# GET OR CREATE USER REFERRAL CODE
# ============================================================

def get_or_create_referral_code(
    db: Session,
    user: User,
) -> str:

    if user.referral_code:
        return user.referral_code

    code = generate_referral_code(
        db=db,
    )

    user.referral_code = code

    db.commit()
    db.refresh(user)

    return code


# ============================================================
# FIND REFERRER BY CODE
# ============================================================

def get_referrer_by_code(
    db: Session,
    referral_code: str,
):
    code = referral_code.strip().upper()

    if not code:
        return None

    return db.scalar(
        select(User).where(
            User.referral_code == code
        )
    )


# ============================================================
# CREATE REFERRAL
# ============================================================

def create_referral(
    db: Session,
    referred_user_id: int,
    referral_code: str,
):
    referral_code = (
        referral_code.strip().upper()
    )

    # --------------------------------------------------------
    # GET REFERRED USER
    # --------------------------------------------------------

    referred_user = db.get(
        User,
        referred_user_id,
    )

    if not referred_user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    # --------------------------------------------------------
    # FIND REFERRER
    # --------------------------------------------------------

    referrer = get_referrer_by_code(
        db=db,
        referral_code=referral_code,
    )

    if not referrer:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_REFERRAL_CODE",
                "message": (
                    "The referral code is invalid."
                ),
            },
        )

    # --------------------------------------------------------
    # PREVENT SELF REFERRAL
    # --------------------------------------------------------

    if referrer.id == referred_user_id:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "SELF_REFERRAL",
                "message": (
                    "You cannot use your own "
                    "referral code."
                ),
            },
        )

    # --------------------------------------------------------
    # CHECK EXISTING REFERRAL
    # --------------------------------------------------------

    existing_referral = db.scalar(
        select(Referral).where(
            Referral.referred_user_id
            == referred_user_id
        )
    )

    if existing_referral:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "REFERRAL_ALREADY_EXISTS",
                "message": (
                    "This user has already been "
                    "referred by another user."
                ),
            },
        )

    # --------------------------------------------------------
    # CREATE REFERRAL
    # --------------------------------------------------------

    referral = Referral(
        referrer_id=referrer.id,
        referred_user_id=referred_user_id,
        referral_code=referral_code,
        status="PENDING",
        reward_amount=REFERRAL_REWARD,
        reward_paid=False,
    )

    db.add(referral)
    db.flush()

    return referral


# ============================================================
# GET USER'S REFERRALS
# ============================================================

def get_user_referrals(
    db: Session,
    user_id: int,
):
    statement = (
        select(Referral)
        .where(
            Referral.referrer_id == user_id
        )
        .order_by(
            Referral.created_at.desc()
        )
    )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET REFERRAL SUMMARY
# ============================================================

def get_referral_summary(
    db: Session,
    user_id: int,
):
    total_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.referrer_id == user_id
        )
    ) or 0

    pending_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.referrer_id == user_id,
            Referral.status == "PENDING",
        )
    ) or 0

    qualified_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.referrer_id == user_id,
            Referral.status == "QUALIFIED",
        )
    ) or 0

    rewarded_referrals = db.scalar(
        select(func.count(Referral.id))
        .where(
            Referral.referrer_id == user_id,
            Referral.status == "REWARDED",
        )
    ) or 0

    total_rewards = db.scalar(
        select(
            func.coalesce(
                func.sum(
                    Referral.reward_amount
                ),
                0,
            )
        )
        .where(
            Referral.referrer_id == user_id,
            Referral.reward_paid.is_(True),
        )
    )

    return {
        "total_referrals": total_referrals,
        "pending_referrals": pending_referrals,
        "qualified_referrals": qualified_referrals,
        "rewarded_referrals": rewarded_referrals,
        "total_rewards": Decimal(
            str(total_rewards or 0)
        ),
    }


# ============================================================
# QUALIFY REFERRAL
# ============================================================

def qualify_referral(
    db: Session,
    user_task_access: UserTaskAccess,
):
    """
    Qualify and reward the referral associated with
    the user who activated Task Access.

    A referral only qualifies when the Task Access
    purchase meets the minimum qualifying amount.
    """

    # --------------------------------------------------------
    # CHECK PURCHASE AMOUNT
    # --------------------------------------------------------

    purchase_amount = Decimal(
        str(user_task_access.amount_paid)
    )

    if (
        purchase_amount
        < QUALIFYING_TASK_ACCESS_PRICE
    ):
        return None

    # --------------------------------------------------------
    # FIND REFERRAL
    # --------------------------------------------------------

    referral = db.scalar(
        select(Referral)
        .where(
            Referral.referred_user_id
            == user_task_access.user_id,
            Referral.status == "PENDING",
        )
        .with_for_update()
    )

    if not referral:
        return None

    # --------------------------------------------------------
    # PREVENT DUPLICATE REWARD
    # --------------------------------------------------------

    if referral.reward_paid:
        return referral

    # --------------------------------------------------------
    # MARK QUALIFIED
    # --------------------------------------------------------

    now = datetime.utcnow()

    referral.status = "QUALIFIED"

    referral.qualifying_purchase_id = (
        user_task_access.id
    )

    referral.qualifying_amount = (
        purchase_amount
    )

    referral.qualified_at = now

    db.flush()

    # --------------------------------------------------------
    # CREDIT REFERRER
    # --------------------------------------------------------

    wallet, transaction = credit_wallet(
        db=db,
        user_id=referral.referrer_id,
        amount=referral.reward_amount,
        transaction_type="REFERRAL_REWARD",
        description=(
            "Referral reward for user "
            f"#{referral.referred_user_id}"
        ),
    )

    # --------------------------------------------------------
    # MARK REWARD PAID
    # --------------------------------------------------------

    referral.status = "REWARDED"

    referral.reward_paid = True

    referral.reward_transaction_reference = (
        transaction.reference
    )

    referral.rewarded_at = now

    create_notification(
        db=db,
        user_id=referral.referrer_id,
        notification_type="REFERRAL_REWARDED",
        title="Referral Reward",
        message=(
            f"You earned ₦{referral.reward_amount:,.2f} "
            "from a successful referral."
        ),
        reference_type="REFERRAL",
        reference_id=referral.id,
    )
    db.flush()

    return referral