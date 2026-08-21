from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.withdrawal import Withdrawal
from app.models.withdrawal_account import WithdrawalAccount
from app.models.user import User

from app.services.wallet_service import (
    debit_wallet,
    debit_task_balance,
    debit_investment_balance,
)

from app.services.email_service import (
    send_withdrawal_approved_email,
    send_withdrawal_rejected_email,
    send_withdrawal_completed_email,
)

from app.services.admin_alert_service import (
    send_admin_withdrawal_approved_alert,
    send_admin_withdrawal_rejected_alert,
)


MINIMUM_WITHDRAWAL = Decimal("7500.00")


# ============================================================
# WITHDRAWAL REFERENCE
# ============================================================

def create_withdrawal_reference() -> str:
    """
    Create a unique PayNova withdrawal reference.
    """
    return f"WD-{uuid4().hex[:16].upper()}"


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
    The user's balance is NOT deducted here.

    Balance deduction happens only when an admin approves
    the withdrawal.
    """

    amount = Decimal(str(amount))

    # --------------------------------------------------------
    # VALIDATE AMOUNT
    # --------------------------------------------------------

    if amount < MINIMUM_WITHDRAWAL:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Minimum withdrawal amount is "
                f"₦{MINIMUM_WITHDRAWAL:,.2f}."
            ),
        )

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=400,
            detail="Withdrawal amount must be greater than zero.",
        )

    # --------------------------------------------------------
    # VALIDATE BALANCE TYPE
    # --------------------------------------------------------

    balance_type = str(balance_type).upper()

    allowed_balance_types = {
        "MAIN",
        "TASK",
        "INVESTMENT",
    }

    if balance_type not in allowed_balance_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid withdrawal balance type.",
        )

    # --------------------------------------------------------
    # GET WITHDRAWAL ACCOUNT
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
                "Your withdrawal account is currently inactive."
            ),
        )

    if not account.is_verified:
        raise HTTPException(
            status_code=400,
            detail=(
                "Your withdrawal account must be verified "
                "before requesting a withdrawal."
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
                "Please wait for it to be processed before "
                "creating another withdrawal."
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

    try:
        db.commit()
        db.refresh(withdrawal)

    except Exception:
        db.rollback()
        raise

    return withdrawal


# ============================================================
# GET USER WITHDRAWALS
# ============================================================

def get_user_withdrawals(
    db: Session,
    user_id: int,
):
    statement = (
        select(Withdrawal)
        .where(
            Withdrawal.user_id == user_id
        )
        .order_by(
            Withdrawal.created_at.desc()
        )
    )

    return db.scalars(statement).all()


# ============================================================
# GET SINGLE USER WITHDRAWAL
# ============================================================

def get_user_withdrawal(
    db: Session,
    user_id: int,
    withdrawal_id: int,
):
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
    statement = (
        select(Withdrawal)
        .where(
            Withdrawal.status == "PENDING"
        )
        .order_by(
            Withdrawal.created_at.asc()
        )
    )

    return db.scalars(statement).all()


# ============================================================
# APPROVE WITHDRAWAL
# ============================================================

def approve_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
):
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

    if withdrawal.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Withdrawal is already "
                f"{withdrawal.status.lower()}."
            ),
        )

    amount = Decimal(
        str(withdrawal.amount)
    )

    # --------------------------------------------------------
    # DEBIT SELECTED BALANCE
    # --------------------------------------------------------

    try:
        if withdrawal.balance_type == "MAIN":

            debit_wallet(
                db=db,
                user_id=withdrawal.user_id,
                amount=amount,
                transaction_type="WITHDRAWAL",
                description=(
                    f"Withdrawal {withdrawal.reference} "
                    f"from main balance."
                ),
            )

        elif withdrawal.balance_type == "TASK":

            debit_task_balance(
                db=db,
                user_id=withdrawal.user_id,
                amount=amount,
                description=(
                    f"Withdrawal {withdrawal.reference} "
                    f"from task balance."
                ),
            )

        elif withdrawal.balance_type == "INVESTMENT":

            debit_investment_balance(
                db=db,
                user_id=withdrawal.user_id,
                amount=amount,
                description=(
                    f"Withdrawal {withdrawal.reference} "
                    f"from investment balance."
                ),
            )

        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid withdrawal balance type.",
            )

        # ----------------------------------------------------
        # APPROVE
        # ----------------------------------------------------

        withdrawal.status = "APPROVED"
        withdrawal.reviewed_by = admin_user_id
        withdrawal.reviewed_at = datetime.utcnow()

        db.commit()
        db.refresh(withdrawal)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # USER EMAIL
    # --------------------------------------------------------

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if user and user.email:
        try:
            send_withdrawal_approved_email(
                to_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
                balance_type=withdrawal.balance_type,
            )
        except Exception:
            pass

    # --------------------------------------------------------
    # ADMIN ALERT
    # --------------------------------------------------------

    try:
        send_admin_withdrawal_approved_alert(
            db=db,
            withdrawal=withdrawal,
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

    if withdrawal.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Withdrawal is already "
                f"{withdrawal.status.lower()}."
            ),
        )

    if not reason or not reason.strip():
        raise HTTPException(
            status_code=400,
            detail="Rejection reason is required.",
        )

    withdrawal.status = "REJECTED"
    withdrawal.reviewed_by = admin_user_id
    withdrawal.reviewed_at = datetime.utcnow()
    withdrawal.rejection_reason = reason.strip()

    try:
        db.commit()
        db.refresh(withdrawal)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # USER EMAIL
    # --------------------------------------------------------

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if user and user.email:
        try:
            send_withdrawal_rejected_email(
                to_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
                reason=withdrawal.rejection_reason,
            )
        except Exception:
            pass

    # --------------------------------------------------------
    # ADMIN ALERT
    # --------------------------------------------------------

    try:
        send_admin_withdrawal_rejected_alert(
            db=db,
            withdrawal=withdrawal,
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

    if withdrawal.status != "APPROVED":
        raise HTTPException(
            status_code=400,
            detail=(
                "Only approved withdrawals can "
                "be marked as completed."
            ),
        )

    now = datetime.utcnow()

    withdrawal.status = "COMPLETED"
    withdrawal.processed_by = admin_user_id
    withdrawal.processed_at = now

    try:
        db.commit()
        db.refresh(withdrawal)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # USER EMAIL
    # --------------------------------------------------------

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if user and user.email:
        try:
            send_withdrawal_completed_email(
                to_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
            )
        except Exception:
            pass

    return withdrawal