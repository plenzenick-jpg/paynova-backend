from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.withdrawal import Withdrawal
from app.models.withdrawal_account import WithdrawalAccount
from app.models.user import User
from app.models.system_settings import SystemSettings

from app.services.wallet_service import (
    debit_wallet,
    debit_task_balance,
    debit_investment_balance,
)

from app.services.admin_alert_service import (
    send_admin_withdrawal_alert,
    send_admin_withdrawal_approved_alert,
    send_admin_withdrawal_rejected_alert,
    send_admin_withdrawal_completed_alert,
)


# ============================================================
# WITHDRAWAL REFERENCE
# ============================================================

def create_withdrawal_reference() -> str:
    """
    Generate a unique PayNova withdrawal reference.
    """

    return f"WD-{uuid4().hex[:16].upper()}"


# ============================================================
# SYSTEM SETTINGS
# ============================================================

def get_system_settings(
    db: Session,
) -> SystemSettings:
    """
    Return the current PayNova system settings.
    """

    system_settings = (
        db.query(SystemSettings)
        .order_by(
            SystemSettings.id.asc()
        )
        .first()
    )

    if not system_settings:
        raise HTTPException(
            status_code=503,
            detail=(
                "PayNova system settings are "
                "currently unavailable."
            ),
        )

    return system_settings


# ============================================================
# GET USER
# ============================================================

def get_user(
    db: Session,
    user_id: int,
) -> User | None:
    """
    Get a PayNova user by ID.
    """

    return db.get(
        User,
        user_id,
    )


# ============================================================
# CREATE WITHDRAWAL
# ============================================================

def create_withdrawal(
    db: Session,
    user_id: int,
    amount: Decimal,
    balance_type: str = "MAIN",
):
    """
    Create a pending withdrawal request.

    IMPORTANT:
    The user's balance is NOT deducted when the withdrawal
    is created.

    Balance deduction occurs only after administrator approval.
    """

    amount = Decimal(str(amount))

    # --------------------------------------------------------
    # SYSTEM SETTINGS
    # --------------------------------------------------------

    system_settings = get_system_settings(
        db=db,
    )

    # --------------------------------------------------------
    # WITHDRAWALS ENABLED
    # --------------------------------------------------------

    if not system_settings.withdrawals_enabled:
        raise HTTPException(
            status_code=503,
            detail=(
                "Withdrawals are currently disabled. "
                "Please try again later."
            ),
        )

    # --------------------------------------------------------
    # AMOUNT VALIDATION
    # --------------------------------------------------------

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=400,
            detail=(
                "Withdrawal amount must be "
                "greater than zero."
            ),
        )

    # --------------------------------------------------------
    # MINIMUM WITHDRAWAL
    # --------------------------------------------------------

    minimum_withdrawal = Decimal(
        str(
            system_settings.minimum_withdrawal
        )
    )

    if amount < minimum_withdrawal:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Minimum withdrawal amount is "
                f"₦{minimum_withdrawal:,.2f}."
            ),
        )

    # --------------------------------------------------------
    # NORMALIZE BALANCE TYPE
    # --------------------------------------------------------

    balance_type = str(
        balance_type
    ).upper().strip()

    allowed_balance_types = {
        "MAIN",
        "TASK",
        "INVESTMENT",
    }

    if balance_type not in allowed_balance_types:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid withdrawal balance type."
            ),
        )

    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    user = get_user(
        db=db,
        user_id=user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail=(
                "Your account is currently inactive."
            ),
        )

    # --------------------------------------------------------
    # WITHDRAWAL ACCOUNT
    # --------------------------------------------------------

    account = db.scalar(
        select(WithdrawalAccount)
        .where(
            WithdrawalAccount.user_id == user_id
        )
    )

    if not account:
        raise HTTPException(
            status_code=400,
            detail=(
                "You must add a withdrawal account "
                "before requesting a withdrawal."
            ),
        )

    if not account.is_active:
        raise HTTPException(
            status_code=400,
            detail=(
                "Your withdrawal account is "
                "currently inactive."
            ),
        )

    if not account.is_verified:
        raise HTTPException(
            status_code=400,
            detail=(
                "Your withdrawal account must be "
                "verified before requesting "
                "a withdrawal."
            ),
        )

    # --------------------------------------------------------
    # PREVENT MULTIPLE PENDING WITHDRAWALS
    # --------------------------------------------------------

    pending_withdrawal = db.scalar(
        select(Withdrawal)
        .where(
            Withdrawal.user_id == user_id,
            Withdrawal.status == "PENDING",
        )
        .limit(1)
    )

    if pending_withdrawal:
        raise HTTPException(
            status_code=400,
            detail=(
                "You already have a pending withdrawal. "
                "Please wait for it to be processed "
                "before creating another withdrawal."
            ),
        )

    # --------------------------------------------------------
    # CREATE WITHDRAWAL
    # --------------------------------------------------------

    withdrawal = Withdrawal(
        user_id=user_id,
        withdrawal_account_id=account.id,
        balance_type=balance_type,
        amount=amount,
        status="PENDING",
        reference=create_withdrawal_reference(),
    )

    db.add(withdrawal)

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    try:
        db.commit()
        db.refresh(withdrawal)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # ADMIN EMAIL
    # --------------------------------------------------------
    #
    # Email failure must NEVER invalidate the withdrawal.
    # The withdrawal has already been committed.
    # --------------------------------------------------------

    try:
        if user.email:
            send_admin_withdrawal_alert(
                user_id=user.id,
                user_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
            )

    except Exception:
        pass

    return withdrawal


# ============================================================
# GET USER WITHDRAWALS
# ============================================================

def get_user_withdrawals(
    db: Session,
    user_id: int,
):
    """
    Return all withdrawals belonging to the user.
    """

    statement = (
        select(Withdrawal)
        .where(
            Withdrawal.user_id == user_id
        )
        .order_by(
            Withdrawal.created_at.desc()
        )
    )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET SINGLE USER WITHDRAWAL
# ============================================================

def get_user_withdrawal(
    db: Session,
    user_id: int,
    withdrawal_id: int,
):
    """
    Return one withdrawal belonging to the user.
    """

    withdrawal = db.scalar(
        select(Withdrawal)
        .where(
            Withdrawal.id == withdrawal_id,
            Withdrawal.user_id == user_id,
        )
    )

    if not withdrawal:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal not found.",
        )

    return withdrawal


# ============================================================
# GET WITHDRAWAL ACCOUNT
# ============================================================

def get_withdrawal_account(
    db: Session,
    user_id: int,
):
    """
    Return the user's withdrawal account.
    """

    return db.scalar(
        select(WithdrawalAccount)
        .where(
            WithdrawalAccount.user_id == user_id
        )
    )


# ============================================================
# GET PENDING WITHDRAWALS
# ============================================================

def get_pending_withdrawals(
    db: Session,
):
    """
    Return all pending withdrawals awaiting
    administrator review.
    """

    statement = (
        select(Withdrawal)
        .where(
            Withdrawal.status == "PENDING"
        )
        .order_by(
            Withdrawal.created_at.asc()
        )
    )

    return db.scalars(
        statement
    ).all()


# ============================================================
# APPROVE WITHDRAWAL
# ============================================================

def approve_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
):
    """
    Approve a pending withdrawal.

    The selected wallet balance is deducted ONLY here.

    Once approved, the withdrawal becomes APPROVED and
    can later be marked COMPLETED after the actual payout.
    """

    # --------------------------------------------------------
    # LOCK WITHDRAWAL
    # --------------------------------------------------------

    withdrawal = db.scalar(
        select(Withdrawal)
        .where(
            Withdrawal.id == withdrawal_id
        )
        .with_for_update()
    )

    if not withdrawal:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal not found.",
        )

    # --------------------------------------------------------
    # STATUS CHECK
    # --------------------------------------------------------

    if withdrawal.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Withdrawal is already "
                f"{withdrawal.status.lower()}."
            ),
        )

    # --------------------------------------------------------
    # ADMIN CHECK
    # --------------------------------------------------------

    admin_user = db.get(
        User,
        admin_user_id,
    )

    if not admin_user:
        raise HTTPException(
            status_code=404,
            detail="Administrator not found.",
        )

    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal owner not found.",
        )

    # --------------------------------------------------------
    # WITHDRAWAL ACCOUNT
    # --------------------------------------------------------

    account = db.get(
        WithdrawalAccount,
        withdrawal.withdrawal_account_id,
    )

    if not account:
        raise HTTPException(
            status_code=400,
            detail=(
                "The withdrawal account associated "
                "with this request no longer exists."
            ),
        )

    if not account.is_active:
        raise HTTPException(
            status_code=400,
            detail=(
                "The withdrawal account is inactive."
            ),
        )

    if not account.is_verified:
        raise HTTPException(
            status_code=400,
            detail=(
                "The withdrawal account is no longer verified."
            ),
        )

    # --------------------------------------------------------
    # AMOUNT
    # --------------------------------------------------------

    amount = Decimal(
        str(withdrawal.amount)
    )

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=400,
            detail="Invalid withdrawal amount.",
        )

    # --------------------------------------------------------
    # DEBIT BALANCE
    # --------------------------------------------------------

    try:

        if withdrawal.balance_type == "MAIN":

            debit_wallet(
                db=db,
                user_id=withdrawal.user_id,
                amount=amount,
                transaction_type="WITHDRAWAL",
                description=(
                    f"Withdrawal "
                    f"{withdrawal.reference} "
                    f"from main balance."
                ),
            )

        elif withdrawal.balance_type == "TASK":

            debit_task_balance(
                db=db,
                user_id=withdrawal.user_id,
                amount=amount,
                description=(
                    f"Withdrawal "
                    f"{withdrawal.reference} "
                    f"from task balance."
                ),
            )

        elif withdrawal.balance_type == "INVESTMENT":

            debit_investment_balance(
                db=db,
                user_id=withdrawal.user_id,
                amount=amount,
                description=(
                    f"Withdrawal "
                    f"{withdrawal.reference} "
                    f"from investment balance."
                ),
            )

        else:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid withdrawal "
                    "balance type."
                ),
            )

        # ----------------------------------------------------
        # MARK APPROVED
        # ----------------------------------------------------

        withdrawal.status = "APPROVED"

        withdrawal.reviewed_by = (
            admin_user_id
        )

        withdrawal.reviewed_at = (
            datetime.utcnow()
        )

        db.commit()
        db.refresh(withdrawal)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # ADMIN APPROVAL EMAIL
    # --------------------------------------------------------

    try:

        if user.email:
            send_admin_withdrawal_approved_alert(
                user_id=user.id,
                user_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
                balance_type=withdrawal.balance_type,
                approved_by=admin_user_id,
            )

    except Exception:
        pass

    return withdrawal


# ============================================================
# REJECT WITHDRAWAL
# ============================================================

def reject_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
    reason: str,
):
    """
    Reject a pending withdrawal.

    No wallet balance is deducted.
    """

    # --------------------------------------------------------
    # LOCK WITHDRAWAL
    # --------------------------------------------------------

    withdrawal = db.scalar(
        select(Withdrawal)
        .where(
            Withdrawal.id == withdrawal_id
        )
        .with_for_update()
    )

    if not withdrawal:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal not found.",
        )

    # --------------------------------------------------------
    # STATUS CHECK
    # --------------------------------------------------------

    if withdrawal.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Withdrawal is already "
                f"{withdrawal.status.lower()}."
            ),
        )

    # --------------------------------------------------------
    # VALIDATE REASON
    # --------------------------------------------------------

    reason = (
        str(reason).strip()
        if reason is not None
        else ""
    )

    if not reason:
        raise HTTPException(
            status_code=400,
            detail="Rejection reason is required.",
        )

    if len(reason) > 1000:
        raise HTTPException(
            status_code=400,
            detail=(
                "Rejection reason cannot exceed "
                "1000 characters."
            ),
        )

    # --------------------------------------------------------
    # ADMIN
    # --------------------------------------------------------

    admin_user = db.get(
        User,
        admin_user_id,
    )

    if not admin_user:
        raise HTTPException(
            status_code=404,
            detail="Administrator not found.",
        )

    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal owner not found.",
        )

    # --------------------------------------------------------
    # UPDATE WITHDRAWAL
    # --------------------------------------------------------

    withdrawal.status = "REJECTED"

    withdrawal.reviewed_by = (
        admin_user_id
    )

    withdrawal.reviewed_at = (
        datetime.utcnow()
    )

    withdrawal.rejection_reason = reason

    # --------------------------------------------------------
    # COMMIT
    # --------------------------------------------------------

    try:

        db.commit()
        db.refresh(withdrawal)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # ADMIN REJECTION EMAIL
    # --------------------------------------------------------

    try:

        if user.email:
            send_admin_withdrawal_rejected_alert(
                user_id=user.id,
                user_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
                reason=withdrawal.rejection_reason,
                rejected_by=admin_user_id,
            )

    except Exception:
        pass

    return withdrawal


# ============================================================
# COMPLETE WITHDRAWAL
# ============================================================

def complete_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
):
    """
    Mark an approved withdrawal as completed.

    IMPORTANT:
    The balance was already deducted during approval.

    This function MUST NOT deduct the balance again.
    """

    # --------------------------------------------------------
    # LOCK WITHDRAWAL
    # --------------------------------------------------------

    withdrawal = db.scalar(
        select(Withdrawal)
        .where(
            Withdrawal.id == withdrawal_id
        )
        .with_for_update()
    )

    if not withdrawal:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal not found.",
        )

    # --------------------------------------------------------
    # STATUS CHECK
    # --------------------------------------------------------

    if withdrawal.status != "APPROVED":
        raise HTTPException(
            status_code=400,
            detail=(
                "Only approved withdrawals can "
                "be marked as completed."
            ),
        )

    # --------------------------------------------------------
    # ADMIN
    # --------------------------------------------------------

    admin_user = db.get(
        User,
        admin_user_id,
    )

    if not admin_user:
        raise HTTPException(
            status_code=404,
            detail="Administrator not found.",
        )

    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal owner not found.",
        )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    withdrawal.status = "COMPLETED"

    withdrawal.processed_by = (
        admin_user_id
    )

    withdrawal.processed_at = (
        datetime.utcnow()
    )

    # --------------------------------------------------------
    # COMMIT
    # --------------------------------------------------------

    try:

        db.commit()
        db.refresh(withdrawal)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # ADMIN COMPLETION EMAIL
    # --------------------------------------------------------

    try:

        if user.email:
            send_admin_withdrawal_completed_alert(
                user_id=user.id,
                user_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
                completed_by=admin_user_id,
            )

    except Exception:
        pass

    return withdrawal