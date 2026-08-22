from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task_access_plan import TaskAccessPlan
from app.models.user_task_access import UserTaskAccess

from app.services.wallet_service import debit_wallet
from app.services.referral_service import qualify_referral


MIN_TASK_ACCESS_PRICE = Decimal("750.00")


# ============================================================
# GET ACTIVE PLANS
# ============================================================

def get_active_plans(
    db: Session,
):
    """
    Return all active Task Access Plans that can currently
    be offered to users.
    """

    return db.scalars(
        select(TaskAccessPlan)
        .where(
            TaskAccessPlan.is_active.is_(True),
            TaskAccessPlan.price >= MIN_TASK_ACCESS_PRICE,
        )
        .order_by(
            TaskAccessPlan.price.asc()
        )
    ).all()


# ============================================================
# GET ACTIVE USER ACCESS
# ============================================================

def get_active_access(
    db: Session,
    user_id: int,
):
    """
    Return the user's newest active Task Access record.

    Expired access is automatically deactivated and treated
    as inactive.
    """

    now = datetime.utcnow()

    access = db.scalar(
        select(UserTaskAccess)
        .where(
            UserTaskAccess.user_id == user_id,
            UserTaskAccess.is_active.is_(True),
        )
        .order_by(
            UserTaskAccess.created_at.desc()
        )
    )

    if not access:
        return None

    # --------------------------------------------------------
    # EXPIRED ACCESS
    # --------------------------------------------------------

    if (
        access.expires_at is not None
        and access.expires_at <= now
    ):
        access.is_active = False
        db.commit()

        return None

    return access


# ============================================================
# GET USER ACCESS
# ============================================================

def get_user_access(
    db: Session,
    user_id: int,
):
    return get_active_access(
        db=db,
        user_id=user_id,
    )


# ============================================================
# CHECK TASK ACCESS
# ============================================================

def has_task_access(
    db: Session,
    user_id: int,
) -> bool:

    access = get_active_access(
        db=db,
        user_id=user_id,
    )

    return access is not None


# ============================================================
# CREATE TASK ACCESS
# ============================================================

def create_task_access(
    db: Session,
    user_id: int,
    task_access_plan_id: int,
    amount_paid: Decimal,
    payment_reference: str | None = None,
):
    """
    Create a UserTaskAccess record for a purchased plan.
    """

    plan = db.scalar(
        select(TaskAccessPlan).where(
            TaskAccessPlan.id == task_access_plan_id
        )
    )

    if not plan:
        raise ValueError(
            "Task access plan not found."
        )

    now = datetime.utcnow()

    access = UserTaskAccess(
        user_id=user_id,
        task_access_plan_id=task_access_plan_id,
        amount_paid=amount_paid,
        payment_reference=payment_reference,
        is_active=True,
        activated_at=now,
        expires_at=(
            now
            + timedelta(
                days=plan.duration_days
            )
        ),
    )

    db.add(access)
    db.flush()

    return access


# ============================================================
# PURCHASE TASK ACCESS PLAN
# ============================================================

def purchase_access_plan(
    db: Session,
    user_id: int,
    plan_id: int,
):
    """
    Purchase a Task Access Plan using the user's main wallet.

    The wallet debit, access creation and referral qualification
    are committed together.
    """

    # --------------------------------------------------------
    # FIND PLAN
    # --------------------------------------------------------

    plan = db.scalar(
        select(TaskAccessPlan)
        .where(
            TaskAccessPlan.id == plan_id,
            TaskAccessPlan.is_active.is_(True),
        )
    )

    if not plan:
        raise ValueError(
            "Task access plan not found."
        )

    # --------------------------------------------------------
    # MINIMUM PRICE CHECK
    # --------------------------------------------------------

    if plan.price < MIN_TASK_ACCESS_PRICE:
        raise ValueError(
            "Task access cannot be purchased below ₦750."
        )

    # --------------------------------------------------------
    # CHECK EXISTING ACCESS
    # --------------------------------------------------------

    existing_access = get_active_access(
        db=db,
        user_id=user_id,
    )

    if existing_access:
        raise ValueError(
            "You already have active task access."
        )

    # --------------------------------------------------------
    # DEBIT MAIN WALLET
    # --------------------------------------------------------

    wallet, transaction = debit_wallet(
        db=db,
        user_id=user_id,
        amount=plan.price,
        transaction_type="TASK_ACCESS_PURCHASE",
        description=(
            f"Purchased {plan.name} task access plan."
        ),
    )

    # --------------------------------------------------------
    # CREATE TASK ACCESS
    # --------------------------------------------------------

    access = create_task_access(
        db=db,
        user_id=user_id,
        task_access_plan_id=plan.id,
        amount_paid=plan.price,
        payment_reference=transaction.reference,
    )

    # --------------------------------------------------------
    # QUALIFY REFERRAL
    # --------------------------------------------------------

    referral = qualify_referral(
        db=db,
        user_task_access=access,
    )

    # --------------------------------------------------------
    # COMMIT EVERYTHING TOGETHER
    # --------------------------------------------------------

    db.commit()

    db.refresh(access)
    db.refresh(wallet)
    db.refresh(transaction)

    if referral:
        db.refresh(referral)

    return access