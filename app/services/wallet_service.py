from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.wallet import Wallet

from sqlalchemy import func, select

from app.models.deposit import Deposit
from app.models.withdrawal import Withdrawal


ZERO = Decimal("0.00")


# ============================================================
# WALLET
# ============================================================

def get_wallet(
    db: Session,
    user_id: int,
):
    """
    Get a user's wallet.

    The wallet is not locked here because this function is also
    used for read-only operations.
    """

    statement = select(Wallet).where(
        Wallet.user_id == user_id
    )

    return db.scalar(statement)


def get_locked_wallet(
    db: Session,
    user_id: int,
):
    """
    Get and lock a user's wallet.

    Use this for every operation that changes money.
    """

    statement = (
        select(Wallet)
        .where(
            Wallet.user_id == user_id
        )
        .with_for_update()
    )

    wallet = db.scalar(statement)

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found.",
        )

    return wallet


# ============================================================
# TRANSACTION REFERENCE
# ============================================================

def create_transaction_reference() -> str:
    return f"PN-{uuid4().hex[:16].upper()}"


# ============================================================
# VALIDATION
# ============================================================

def validate_amount(amount: Decimal):
    if amount <= ZERO:
        raise HTTPException(
            status_code=400,
            detail="Amount must be greater than zero.",
        )


# ============================================================
# MAIN WALLET CREDIT
# ============================================================

def credit_wallet(
    db: Session,
    user_id: int,
    amount: Decimal,
    transaction_type: str,
    description: str | None = None,
):
    """
    Credit the MAIN wallet.

    Used for:
    - Approved deposits
    - Main-wallet refunds
    - Admin credits
    - Other main-wallet credits
    """

    validate_amount(amount)

    wallet = get_locked_wallet(
        db=db,
        user_id=user_id,
    )

    balance_before = Decimal(
        str(wallet.main_balance or ZERO)
    )

    balance_after = (
        balance_before + amount
    )

    wallet.main_balance = balance_after

    # Keep compatibility with the existing system.
    wallet.available_balance = balance_after

    transaction = Transaction(
        user_id=user_id,
        transaction_type=transaction_type,
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=description,
    )

    db.add(transaction)

    return wallet, transaction


# ============================================================
# MAIN WALLET DEBIT
# ============================================================

def debit_wallet(
    db: Session,
    user_id: int,
    amount: Decimal,
    transaction_type: str,
    description: str | None = None,
):
    """
    Debit the MAIN wallet.
    """

    validate_amount(amount)

    wallet = get_locked_wallet(
        db=db,
        user_id=user_id,
    )

    balance_before = Decimal(
        str(wallet.main_balance or ZERO)
    )

    if balance_before < amount:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Insufficient wallet balance.",
                "required": str(amount),
                "available": str(balance_before),
            },
        )

    balance_after = (
        balance_before - amount
    )

    wallet.main_balance = balance_after
    wallet.available_balance = balance_after

    transaction = Transaction(
        user_id=user_id,
        transaction_type=transaction_type,
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=description,
    )

    db.add(transaction)

    return wallet, transaction


# ============================================================
# TASK BALANCE CREDIT
# ============================================================

def credit_task_balance(
    db: Session,
    user_id: int,
    amount: Decimal,
    description: str | None = None,
):
    """
    Credit task earnings.
    """

    validate_amount(amount)

    wallet = get_locked_wallet(
        db=db,
        user_id=user_id,
    )

    balance_before = Decimal(
        str(wallet.task_balance or ZERO)
    )

    balance_after = (
        balance_before + amount
    )

    wallet.task_balance = balance_after

    transaction = Transaction(
        user_id=user_id,
        transaction_type="TASK_REWARD",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=description,
    )

    db.add(transaction)

    return wallet, transaction


# ============================================================
# TASK BALANCE DEBIT
# ============================================================

def debit_task_balance(
    db: Session,
    user_id: int,
    amount: Decimal,
    description: str | None = None,
):
    """
    Debit task earnings.
    """

    validate_amount(amount)

    wallet = get_locked_wallet(
        db=db,
        user_id=user_id,
    )

    balance_before = Decimal(
        str(wallet.task_balance or ZERO)
    )

    if balance_before < amount:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Insufficient task balance.",
                "required": str(amount),
                "available": str(balance_before),
            },
        )

    balance_after = (
        balance_before - amount
    )

    wallet.task_balance = balance_after

    transaction = Transaction(
        user_id=user_id,
        transaction_type="TASK_WITHDRAWAL",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=description,
    )

    db.add(transaction)

    return wallet, transaction


# ============================================================
# INVESTMENT BALANCE CREDIT
# ============================================================

def credit_investment_balance(
    db: Session,
    user_id: int,
    amount: Decimal,
    description: str | None = None,
):
    """
    Credit investment profits.
    """

    validate_amount(amount)

    wallet = get_locked_wallet(
        db=db,
        user_id=user_id,
    )

    balance_before = Decimal(
        str(wallet.investment_balance or ZERO)
    )

    balance_after = (
        balance_before + amount
    )

    wallet.investment_balance = balance_after

    transaction = Transaction(
        user_id=user_id,
        transaction_type="INVESTMENT_PROFIT",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=description,
    )

    db.add(transaction)

    return wallet, transaction


# ============================================================
# INVESTMENT BALANCE DEBIT
# ============================================================

def debit_investment_balance(
    db: Session,
    user_id: int,
    amount: Decimal,
    description: str | None = None,
):
    """
    Debit investment earnings.
    """

    validate_amount(amount)

    wallet = get_locked_wallet(
        db=db,
        user_id=user_id,
    )

    balance_before = Decimal(
        str(wallet.investment_balance or ZERO)
    )

    if balance_before < amount:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Insufficient investment balance.",
                "required": str(amount),
                "available": str(balance_before),
            },
        )

    balance_after = (
        balance_before - amount
    )

    wallet.investment_balance = balance_after

    transaction = Transaction(
        user_id=user_id,
        transaction_type="INVESTMENT_WITHDRAWAL",
        amount=amount,
        balance_before=balance_before,
        balance_after=balance_after,
        status="COMPLETED",
        reference=create_transaction_reference(),
        description=description,
    )

    db.add(transaction)

    return wallet, transaction

def get_wallet_dashboard(
    db: Session,
    user_id: int,
):
    wallet = get_wallet(
        db=db,
        user_id=user_id,
    )

    if not wallet:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found.",
        )

    main_balance = Decimal(
        str(wallet.main_balance or 0)
    )

    task_balance = Decimal(
        str(wallet.task_balance or 0)
    )

    investment_balance = Decimal(
        str(wallet.investment_balance or 0)
    )

    total_balance = (
        main_balance
        + task_balance
        + investment_balance
    )

    pending_deposits = db.scalar(
        select(func.count(Deposit.id))
        .where(
            Deposit.user_id == user_id,
            Deposit.status == "PENDING",
        )
    ) or 0

    pending_withdrawals = db.scalar(
        select(func.count(Withdrawal.id))
        .where(
            Withdrawal.user_id == user_id,
            Withdrawal.status == "PENDING",
        )
    ) or 0

    return {
        "main_balance": main_balance,
        "task_balance": task_balance,
        "investment_balance": investment_balance,
        "total_balance": total_balance,
        "available_balance": Decimal(
            str(wallet.available_balance or 0)
        ),
        "pending_deposits": pending_deposits,
        "pending_withdrawals": pending_withdrawals,
    }