from datetime import datetime
from decimal import Decimal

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
                detail=(
                    "Invalid withdrawal balance type."
                ),
            )

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # APPROVE
    # --------------------------------------------------------

    withdrawal.status = "APPROVED"
    withdrawal.reviewed_by = admin_user_id
    withdrawal.reviewed_at = datetime.utcnow()

    db.commit()
    db.refresh(withdrawal)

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

    db.commit()
    db.refresh(withdrawal)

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

    db.commit()
    db.refresh(withdrawal)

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


# ============================================================
# GET WITHDRAWAL ACCOUNT
# ============================================================

def get_withdrawal_account(
    db: Session,
    user_id: int,
):
    return db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id
        )
    )