from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.wallet import Wallet
from app.models.withdrawal import Withdrawal
from app.models.withdrawal_account import WithdrawalAccount
from app.models.user import User

from app.services.email_service import (
    send_withdrawal_requested_email,
)

from app.services.admin_alert_service import (
    send_admin_new_withdrawal_alert,
)


# ============================================================
# SETTINGS
# ============================================================

MINIMUM_WITHDRAWAL = Decimal("7500.00")

VALID_BALANCE_TYPES = {
    "MAIN",
    "TASK",
    "INVESTMENT",
}

PENDING_WITHDRAWAL_STATUSES = {
    "PENDING",
    "APPROVED",
    "PROCESSING",
}


# ============================================================
# REFERENCE
# ============================================================

def create_withdrawal_reference() -> str:
    return f"WD-{uuid4().hex[:16].upper()}"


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
# GET SINGLE WITHDRAWAL
# ============================================================

def get_user_withdrawal(
    db: Session,
    user_id: int,
    withdrawal_id: int,
):
    withdrawal = db.scalar(
        select(Withdrawal).where(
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
# GET PENDING WITHDRAWAL TOTAL
# ============================================================

def get_pending_withdrawal_amount(
    db: Session,
    user_id: int,
    balance_type: str,
) -> Decimal:
    """
    Calculate funds already reserved by pending/
    approved/processing withdrawals.

    These amounts cannot be requested again.
    """

    pending_amount = db.scalar(
        select(
            func.coalesce(
                func.sum(Withdrawal.amount),
                0,
            )
        )
        .where(
            Withdrawal.user_id == user_id,
            Withdrawal.balance_type == balance_type,
            Withdrawal.status.in_(
                PENDING_WITHDRAWAL_STATUSES
            ),
        )
    )

    return Decimal(
        str(pending_amount or 0)
    )


# ============================================================
# CREATE WITHDRAWAL
# ============================================================

def create_withdrawal(
    db: Session,
    user_id: int,
    amount: Decimal,
    balance_type: str,
):
    """
    Create a pending withdrawal request.

    The wallet is locked while checking the balance.

    Funds are not permanently deducted at this stage.
    Instead, existing pending/processing withdrawals are
    treated as reserved funds.

    Actual wallet deduction should happen when the
    withdrawal is approved/processed.
    """

    # ---------------------------------------------------------
    # NORMALIZE BALANCE TYPE
    # ---------------------------------------------------------

    balance_type = str(
        balance_type
    ).upper().strip()

    # ---------------------------------------------------------
    # VALIDATE BALANCE TYPE
    # ---------------------------------------------------------

    if balance_type not in VALID_BALANCE_TYPES:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_BALANCE_TYPE",
                "message": (
                    "Invalid withdrawal balance type. "
                    "Use MAIN, TASK, or INVESTMENT."
                ),
            },
        )

    # ---------------------------------------------------------
    # VALIDATE AMOUNT
    # ---------------------------------------------------------

    amount = Decimal(str(amount))

    if amount <= Decimal("0"):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_AMOUNT",
                "message": (
                    "Withdrawal amount must be greater than zero."
                ),
            },
        )

    if amount < MINIMUM_WITHDRAWAL:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "MINIMUM_WITHDRAWAL",
                "message": (
                    "Minimum withdrawal amount is ₦7,500."
                ),
                "minimum": str(
                    MINIMUM_WITHDRAWAL
                ),
            },
        )

    # ---------------------------------------------------------
    # CHECK WITHDRAWAL ACCOUNT
    # ---------------------------------------------------------

    withdrawal_account = db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id,
            WithdrawalAccount.is_active.is_(True),
            WithdrawalAccount.is_verified.is_(True),
        )
    )

    if not withdrawal_account:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "WITHDRAWAL_ACCOUNT_REQUIRED",
                "message": (
                    "Please add and verify your withdrawal "
                    "account in Settings before withdrawing."
                ),
            },
        )

    # ---------------------------------------------------------
    # LOCK WALLET
    # ---------------------------------------------------------

    wallet = db.scalar(
        select(Wallet)
        .where(
            Wallet.user_id == user_id
        )
        .with_for_update()
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found.",
        )

    # ---------------------------------------------------------
    # GET WALLET BALANCE
    # ---------------------------------------------------------

    if balance_type == "MAIN":

        wallet_balance = Decimal(
            str(wallet.main_balance or 0)
        )

    elif balance_type == "TASK":

        wallet_balance = Decimal(
            str(wallet.task_balance or 0)
        )

    else:

        wallet_balance = Decimal(
            str(wallet.investment_balance or 0)
        )

    # ---------------------------------------------------------
    # GET RESERVED FUNDS
    # ---------------------------------------------------------

    reserved_amount = (
        get_pending_withdrawal_amount(
            db=db,
            user_id=user_id,
            balance_type=balance_type,
        )
    )

    # ---------------------------------------------------------
    # CALCULATE ACTUAL AVAILABLE BALANCE
    # ---------------------------------------------------------

    available_balance = (
        wallet_balance - reserved_amount
    )

    if available_balance < amount:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INSUFFICIENT_BALANCE",
                "message": "Insufficient available balance.",
                "balance_type": balance_type,
                "required": str(amount),
                "available": str(
                    max(
                        available_balance,
                        Decimal("0"),
                    )
                ),
                "reserved": str(
                    reserved_amount
                ),
            },
        )

    # ---------------------------------------------------------
    # CREATE PENDING WITHDRAWAL
    # ---------------------------------------------------------

    withdrawal = Withdrawal(
        user_id=user_id,
        withdrawal_account_id=withdrawal_account.id,
        balance_type=balance_type,
        amount=amount,
        status="PENDING",
        reference=create_withdrawal_reference(),
    )

    db.add(withdrawal)

    # ---------------------------------------------------------
    # COMMIT
    # ---------------------------------------------------------

    db.commit()
    db.refresh(withdrawal)

    # ---------------------------------------------------------
    # ADMIN ALERT
    # ---------------------------------------------------------

    try:
        send_admin_new_withdrawal_alert(
            db=db,
            withdrawal=withdrawal,
        )
    except Exception:
        # Notification failure must not invalidate
        # an already-created financial request.
        pass

    # ---------------------------------------------------------
    # USER EMAIL
    # ---------------------------------------------------------

    user = db.get(
        User,
        user_id,
    )

    if user and user.email:

        try:
            send_withdrawal_requested_email(
                to_email=user.email,
                amount=withdrawal.amount,
                withdrawal_reference=withdrawal.reference,
            )
        except Exception:
            # Email failure must not invalidate
            # the withdrawal request.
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