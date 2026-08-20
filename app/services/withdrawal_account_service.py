from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.withdrawal_account import WithdrawalAccount
from app.schemas.withdrawal_account import (
    WithdrawalAccountCreate,
    WithdrawalAccountUpdate,
)


# ============================================================
# GET USER WITHDRAWAL ACCOUNT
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


# ============================================================
# CREATE WITHDRAWAL ACCOUNT
# ============================================================

def create_withdrawal_account(
    db: Session,
    user_id: int,
    data: WithdrawalAccountCreate,
):
    existing = db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id
        )
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Withdrawal account already exists. Update your existing account instead.",
        )

    account = WithdrawalAccount(
        user_id=user_id,
        account_name=data.account_name.strip(),
        account_number=data.account_number.strip(),
        bank_name=data.bank_name.strip(),
        bank_code=(
            data.bank_code.strip()
            if data.bank_code
            else None
        ),
        is_verified=False,
        is_active=True,
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


# ============================================================
# UPDATE WITHDRAWAL ACCOUNT
# ============================================================

def update_withdrawal_account(
    db: Session,
    user_id: int,
    data: WithdrawalAccountUpdate,
):
    account = db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id
        )
    )

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal account not found.",
        )

    banking_details_changed = False

    if data.account_name is not None:
        new_value = data.account_name.strip()

        if new_value != account.account_name:
            account.account_name = new_value
            banking_details_changed = True

    if data.account_number is not None:
        new_value = data.account_number.strip()

        if new_value != account.account_number:
            account.account_number = new_value
            banking_details_changed = True

    if data.bank_name is not None:
        new_value = data.bank_name.strip()

        if new_value != account.bank_name:
            account.bank_name = new_value
            banking_details_changed = True

    if data.bank_code is not None:
        new_value = data.bank_code.strip()

        if new_value != account.bank_code:
            account.bank_code = new_value
            banking_details_changed = True

    # Changing actual banking information requires
    # verification again.
    if banking_details_changed:
        account.is_verified = False
        account.is_active = True

    db.commit()
    db.refresh(account)

    return account

# ============================================================
# DELETE / DISABLE WITHDRAWAL ACCOUNT
# ============================================================

def disable_withdrawal_account(
    db: Session,
    user_id: int,
):
    account = db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id
        )
    )

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Withdrawal account not found.",
        )

    account.is_active = False

    db.commit()

    return {
        "message": "Withdrawal account disabled successfully."
    }


# ============================================================
# MASK ACCOUNT NUMBER
# ============================================================

def mask_account_number(
    account_number: str,
) -> str:
    """
    Mask an account number while keeping
    the final four digits visible.

    Example:

    1234567890 -> ******7890
    """

    if len(account_number) <= 4:
        return "*" * len(account_number)

    return (
        "*" * (len(account_number) - 4)
        + account_number[-4:]
    )