from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.deposit import Deposit
from app.models.withdrawal import Withdrawal
from app.models.user import User

from app.services.wallet_service import credit_wallet

from app.services.withdrawal_service import (
    approve_withdrawal,
    reject_withdrawal,
    complete_withdrawal,
)


# ============================================================
# ADMIN — DEPOSITS
# ============================================================

def get_admin_deposits(
    db: Session,
    status_filter: str | None = None,
):
    """
    Return deposits for the admin wallet-management screen.
    """

    statement = (
        select(Deposit)
        .order_by(
            Deposit.created_at.desc()
        )
    )

    if status_filter:
        statement = statement.where(
            Deposit.status
            == status_filter.upper()
        )

    return db.scalars(statement).all()


# ============================================================
# ADMIN — SINGLE DEPOSIT
# ============================================================

def get_admin_deposit(
    db: Session,
    deposit_id: int,
):
    deposit = db.scalar(
        select(Deposit)
        .where(
            Deposit.id == deposit_id
        )
    )

    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found.",
        )

    return deposit


# ============================================================
# APPROVE DEPOSIT
# ============================================================

def approve_deposit(
    db: Session,
    deposit_id: int,
    admin_user_id: int,
    admin_note: str | None = None,
):
    """
    Approve a pending deposit and credit the user's wallet.

    IMPORTANT:
    The wallet is credited ONLY here.
    """

    deposit = db.scalar(
        select(Deposit)
        .where(
            Deposit.id == deposit_id
        )
        .with_for_update()
    )

    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found.",
        )

    # --------------------------------------------------------
    # PREVENT DUPLICATE APPROVAL
    # --------------------------------------------------------

    if deposit.status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Deposit is already "
                f"{deposit.status.lower()}."
            ),
        )

    amount = Decimal(
        str(deposit.amount)
    )

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid deposit amount.",
        )

    # --------------------------------------------------------
    # CREDIT USER WALLET
    # --------------------------------------------------------

    try:
        credit_wallet(
            db=db,
            user_id=deposit.user_id,
            amount=amount,
            transaction_type="DEPOSIT",
            description=(
                f"Deposit {deposit.reference} "
                f"approved by administrator."
            ),
        )

        # ----------------------------------------------------
        # MARK DEPOSIT APPROVED
        # ----------------------------------------------------

        deposit.status = "APPROVED"
        deposit.reviewed_by = admin_user_id
        deposit.reviewed_at = datetime.utcnow()

        if admin_note:
            deposit.admin_note = admin_note.strip()

        db.commit()
        db.refresh(deposit)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise

    return deposit


# ============================================================
# REJECT DEPOSIT
# ============================================================

def reject_deposit(
    db: Session,
    deposit_id: int,
    admin_user_id: int,
    reason: str,
):
    """
    Reject a pending deposit.

    Rejected deposits NEVER credit the wallet.
    """

    deposit = db.scalar(
        select(Deposit)
        .where(
            Deposit.id == deposit_id
        )
        .with_for_update()
    )

    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found.",
        )

    if deposit.status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Deposit is already "
                f"{deposit.status.lower()}."
            ),
        )

    reason = (reason or "").strip()

    if not reason:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rejection reason is required.",
        )

    # --------------------------------------------------------
    # REJECT
    # --------------------------------------------------------

    deposit.status = "REJECTED"
    deposit.reviewed_by = admin_user_id
    deposit.reviewed_at = datetime.utcnow()
    deposit.admin_note = reason

    try:
        db.commit()
        db.refresh(deposit)

    except Exception:
        db.rollback()
        raise

    return deposit


# ============================================================
# ADMIN — WITHDRAWALS
# ============================================================

def get_admin_withdrawals(
    db: Session,
    status_filter: str | None = None,
):
    """
    Return withdrawals for admin wallet management.
    """

    statement = (
        select(Withdrawal)
        .order_by(
            Withdrawal.created_at.desc()
        )
    )

    if status_filter:
        statement = statement.where(
            Withdrawal.status
            == status_filter.upper()
        )

    return db.scalars(statement).all()


# ============================================================
# ADMIN — SINGLE WITHDRAWAL
# ============================================================

def get_admin_withdrawal(
    db: Session,
    withdrawal_id: int,
):
    withdrawal = db.scalar(
        select(Withdrawal)
        .where(
            Withdrawal.id == withdrawal_id
        )
    )

    if not withdrawal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Withdrawal not found.",
        )

    return withdrawal


# ============================================================
# APPROVE WITHDRAWAL
# ============================================================

def admin_approve_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
):
    """
    Approve a withdrawal.

    The existing withdrawal service performs the balance
    deduction and records the approval.
    """

    return approve_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=admin_user_id,
    )


# ============================================================
# REJECT WITHDRAWAL
# ============================================================

def admin_reject_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
    reason: str,
):
    """
    Reject a pending withdrawal.

    Since the current withdrawal flow does not deduct the
    user's balance until approval, rejection requires no
    balance refund.
    """

    return reject_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=admin_user_id,
        reason=reason,
    )


# ============================================================
# COMPLETE WITHDRAWAL
# ============================================================

def admin_complete_withdrawal(
    db: Session,
    withdrawal_id: int,
    admin_user_id: int,
):
    """
    Mark an approved withdrawal as completed after the
    administrator has actually processed the payout.
    """

    return complete_withdrawal(
        db=db,
        withdrawal_id=withdrawal_id,
        admin_user_id=admin_user_id,
    )