from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.user import User
from app.models.wallet import Wallet
from app.services.wallet_service import create_transaction_reference


VALID_BALANCE_TYPES = {
    "MAIN",
    "TASK",
    "INVESTMENT",
}


# ============================================================
# GET USER WALLET
# ============================================================

def get_admin_user_wallet(
    db: Session,
    user_id: int,
):
    user = db.scalar(
        select(User).where(
            User.id == user_id,
        )
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    wallet = db.scalar(
        select(Wallet).where(
            Wallet.user_id == user_id,
        )
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="User wallet not found.",
        )

    return wallet


# ============================================================
# GET BALANCE
# ============================================================

def get_balance(
    wallet: Wallet,
    balance_type: str,
) -> Decimal:
    balance_type = balance_type.upper().strip()

    if balance_type == "MAIN":
        return Decimal(
            str(wallet.main_balance or 0)
        )

    if balance_type == "TASK":
        return Decimal(
            str(wallet.task_balance or 0)
        )

    if balance_type == "INVESTMENT":
        return Decimal(
            str(wallet.investment_balance or 0)
        )

    raise HTTPException(
        status_code=400,
        detail={
            "code": "INVALID_BALANCE_TYPE",
            "message": (
                "Balance type must be "
                "MAIN, TASK, or INVESTMENT."
            ),
        },
    )


# ============================================================
# SET BALANCE
# ============================================================

def set_balance(
    wallet: Wallet,
    balance_type: str,
    amount: Decimal,
):
    balance_type = balance_type.upper().strip()

    if balance_type == "MAIN":
        wallet.main_balance = amount
        wallet.available_balance = amount

    elif balance_type == "TASK":
        wallet.task_balance = amount

    elif balance_type == "INVESTMENT":
        wallet.investment_balance = amount

    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid balance type.",
        )


# ============================================================
# MANUAL CREDIT
# ============================================================

def admin_credit_wallet(
    db: Session,
    user_id: int,
    amount: Decimal,
    balance_type: str,
    reason: str,
    admin_user_id: int,
):
    amount = Decimal(str(amount))

    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Credit amount must be greater than zero.",
        )

    reason = reason.strip()

    if not reason:
        raise HTTPException(
            status_code=400,
            detail="A reason is required.",
        )

    balance_type = balance_type.upper().strip()

    if balance_type not in VALID_BALANCE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid balance type.",
        )

    wallet = db.scalar(
        select(Wallet)
        .where(
            Wallet.user_id == user_id,
        )
        .with_for_update()
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="User wallet not found.",
        )

    balance_before = get_balance(
        wallet=wallet,
        balance_type=balance_type,
    )

    balance_after = (
        balance_before + amount
    )

    set_balance(
        wallet=wallet,
        balance_type=balance_type,
        amount=balance_after,
    )

    transaction = Transaction(
        user_id=user_id,
        transaction_type="ADMIN_CREDIT",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=(
            f"Admin credit ({balance_type}): "
            f"{reason}. "
            f"Admin ID: {admin_user_id}"
        ),
    )

    db.add(transaction)

    db.commit()
    db.refresh(wallet)
    db.refresh(transaction)

    return wallet, transaction


# ============================================================
# MANUAL DEBIT
# ============================================================

def admin_debit_wallet(
    db: Session,
    user_id: int,
    amount: Decimal,
    balance_type: str,
    reason: str,
    admin_user_id: int,
):
    amount = Decimal(str(amount))

    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Debit amount must be greater than zero.",
        )

    reason = reason.strip()

    if not reason:
        raise HTTPException(
            status_code=400,
            detail="A reason is required.",
        )

    balance_type = balance_type.upper().strip()

    if balance_type not in VALID_BALANCE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Invalid balance type.",
        )

    wallet = db.scalar(
        select(Wallet)
        .where(
            Wallet.user_id == user_id,
        )
        .with_for_update()
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="User wallet not found.",
        )

    balance_before = get_balance(
        wallet=wallet,
        balance_type=balance_type,
    )

    if balance_before < amount:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INSUFFICIENT_BALANCE",
                "message": (
                    "User does not have enough "
                    "funds for this debit."
                ),
                "available": float(balance_before),
            },
        )

    balance_after = (
        balance_before - amount
    )

    set_balance(
        wallet=wallet,
        balance_type=balance_type,
        amount=balance_after,
    )

    transaction = Transaction(
        user_id=user_id,
        transaction_type="ADMIN_DEBIT",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=(
            f"Admin debit ({balance_type}): "
            f"{reason}. "
            f"Admin ID: {admin_user_id}"
        ),
    )

    db.add(transaction)

    db.commit()
    db.refresh(wallet)
    db.refresh(transaction)

    return wallet, transaction