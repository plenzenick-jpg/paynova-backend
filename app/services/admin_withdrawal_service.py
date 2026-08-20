from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.wallet import Wallet
from app.models.withdrawal import Withdrawal
from app.models.user import User

from app.services.wallet_service import (
    create_transaction_reference,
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

    wallet = db.scalar(
        select(Wallet)
        .where(
            Wallet.user_id == withdrawal.user_id
        )
        .with_for_update()
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="User wallet not found.",
        )

    amount = Decimal(
        str(withdrawal.amount)
    )

    # ========================================================
    # DETERMINE BALANCE
    # ========================================================

    if withdrawal.balance_type == "MAIN":

        balance_before = Decimal(
            str(wallet.main_balance or 0)
        )

        if balance_before < amount:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Insufficient main wallet balance."
                ),
            )

        balance_after = (
            balance_before - amount
        )

        wallet.main_balance = balance_after
        wallet.available_balance = balance_after

    elif withdrawal.balance_type == "TASK":

        balance_before = Decimal(
            str(wallet.task_balance or 0)
        )

        if balance_before < amount:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Insufficient task balance."
                ),
            )

        balance_after = (
            balance_before - amount
        )

        wallet.task_balance = balance_after

    elif withdrawal.balance_type == "INVESTMENT":

        balance_before = Decimal(
            str(wallet.investment_balance or 0)
        )

        if balance_before < amount:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Insufficient investment balance."
                ),
            )

        balance_after = (
            balance_before - amount
        )

        wallet.investment_balance = balance_after

    else:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid withdrawal balance type."
            ),
        )

    # ========================================================
    # CREATE TRANSACTION
    # ========================================================

    transaction = Transaction(
        user_id=withdrawal.user_id,
        transaction_type="WITHDRAWAL",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=(
            f"Withdrawal {withdrawal.reference} "
            f"from "
            f"{withdrawal.balance_type.lower()} "
            f"balance."
        ),
    )

    db.add(transaction)

    # ========================================================
    # APPROVE
    # ========================================================

    withdrawal.status = "APPROVED"
    withdrawal.reviewed_by = admin_user_id
    withdrawal.reviewed_at = datetime.utcnow()

    db.commit()
    db.refresh(withdrawal)

    # ========================================================
    # USER EMAIL
    # ========================================================

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if user and user.email:
        send_withdrawal_approved_email(
            to_email=user.email,
            amount=withdrawal.amount,
            withdrawal_reference=withdrawal.reference,
            balance_type=withdrawal.balance_type,
        )

    # ========================================================
    # ADMIN ALERT
    # ========================================================

    send_admin_withdrawal_approved_alert(
        db=db,
        withdrawal=withdrawal,
    )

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

    if not reason.strip():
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

    # ========================================================
    # USER EMAIL
    # ========================================================

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if user and user.email:
        send_withdrawal_rejected_email(
            to_email=user.email,
            amount=withdrawal.amount,
            withdrawal_reference=withdrawal.reference,
            reason=withdrawal.rejection_reason,
        )

    # ========================================================
    # ADMIN ALERT
    # ========================================================

    send_admin_withdrawal_rejected_alert(
        db=db,
        withdrawal=withdrawal,
    )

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

    # ========================================================
    # USER EMAIL
    # ========================================================

    user = db.get(
        User,
        withdrawal.user_id,
    )

    if user and user.email:
        send_withdrawal_completed_email(
            to_email=user.email,
            amount=withdrawal.amount,
            withdrawal_reference=withdrawal.reference,
        )

    return withdrawal