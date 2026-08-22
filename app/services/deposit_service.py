from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.deposit import Deposit
from app.models.system_settings import SystemSettings
from app.models.user import User


# ============================================================
# GET SYSTEM SETTINGS
# ============================================================

def _get_settings(
    db: Session,
) -> SystemSettings:
    settings = (
        db.query(SystemSettings)
        .order_by(SystemSettings.id.asc())
        .first()
    )

    if not settings:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "PayNova system settings are not "
                "currently available."
            ),
        )

    return settings


# ============================================================
# GET ACTIVE DEPOSIT ACCOUNT
# ============================================================

def get_deposit_account(
    db: Session,
):
    """
    Return the currently active administrator-configured
    deposit account.
    """

    settings = _get_settings(db)

    # --------------------------------------------------------
    # GLOBAL DEPOSIT SWITCH
    # --------------------------------------------------------

    if not settings.deposits_enabled:
        return None

    # --------------------------------------------------------
    # DEPOSIT ACCOUNT SWITCH
    # --------------------------------------------------------

    if not settings.deposit_account_active:
        return None

    # --------------------------------------------------------
    # ACCOUNT COMPLETENESS
    # --------------------------------------------------------

    if not settings.deposit_bank_name:
        return None

    if not settings.deposit_account_name:
        return None

    if not settings.deposit_account_number:
        return None

    return {
        "bank_name": settings.deposit_bank_name,
        "account_name": settings.deposit_account_name,
        "account_number": settings.deposit_account_number,
        "active": True,
    }


# ============================================================
# CREATE DEPOSIT
# ============================================================

def create_deposit(
    db: Session,
    user_id: int,
    amount: Decimal,
):
    """
    Create a pending deposit request.

    IMPORTANT:
    - Wallet is NOT credited here.
    - Deposit account details are snapshotted.
    - Email notification is NOT sent here.
    - The router/background task handles the admin alert
      after the transaction has successfully committed.
    """

    amount = Decimal(str(amount))

    # --------------------------------------------------------
    # VALIDATE AMOUNT
    # --------------------------------------------------------

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Deposit amount must be greater than zero."
            ),
        )

    # --------------------------------------------------------
    # GET SETTINGS
    # --------------------------------------------------------

    settings = _get_settings(db)

    # --------------------------------------------------------
    # GLOBAL DEPOSIT SWITCH
    # --------------------------------------------------------

    if not settings.deposits_enabled:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposits are currently disabled. "
                "Please try again later."
            ),
        )

    # --------------------------------------------------------
    # MINIMUM DEPOSIT
    # --------------------------------------------------------

    minimum_deposit = Decimal(
        str(settings.minimum_deposit)
    )

    if amount < minimum_deposit:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Minimum deposit amount is "
                f"₦{minimum_deposit:,.2f}."
            ),
        )

    # --------------------------------------------------------
    # DEPOSIT ACCOUNT MUST BE ACTIVE
    # --------------------------------------------------------

    if not settings.deposit_account_active:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposit account is currently unavailable. "
                "Please try again later."
            ),
        )

    # --------------------------------------------------------
    # VALIDATE ACCOUNT CONFIGURATION
    # --------------------------------------------------------

    if not settings.deposit_bank_name:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposit bank account is not configured."
            ),
        )

    if not settings.deposit_account_name:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposit account name is not configured."
            ),
        )

    if not settings.deposit_account_number:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposit account number is not configured."
            ),
        )

    # --------------------------------------------------------
    # GET USER
    # --------------------------------------------------------

    user = (
        db.query(User)
        .filter(
            User.id == user_id,
        )
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    # --------------------------------------------------------
    # GENERATE REFERENCE
    # --------------------------------------------------------

    reference = (
        f"PN-DEP-{uuid4().hex[:16].upper()}"
    )

    # --------------------------------------------------------
    # SNAPSHOT DEPOSIT ACCOUNT
    # --------------------------------------------------------

    deposit = Deposit(
        user_id=user_id,
        amount=amount,
        status="PENDING",
        reference=reference,

        bank_name=settings.deposit_bank_name,
        account_name=settings.deposit_account_name,
        account_number=settings.deposit_account_number,
    )

    db.add(deposit)

    # --------------------------------------------------------
    # COMMIT
    # --------------------------------------------------------

    try:
        db.commit()
        db.refresh(deposit)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return deposit


# ============================================================
# CONFIRM PAYMENT
# ============================================================

def confirm_deposit(
    db: Session,
    user_id: int,
    deposit_id: int,
    payment_reference: str,
):
    """
    Record the user's payment reference.

    This does NOT:
    - approve the deposit
    - credit the wallet
    - send an admin email

    Admin notification for payment confirmation can be
    added separately if desired.
    """

    deposit = (
        db.query(Deposit)
        .filter(
            Deposit.id == deposit_id,
            Deposit.user_id == user_id,
        )
        .first()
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
                "This deposit can no longer be confirmed."
            ),
        )

    payment_reference = (
        payment_reference or ""
    ).strip()

    if not payment_reference:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment reference is required.",
        )

    deposit.payment_reference = payment_reference

    try:
        db.commit()
        db.refresh(deposit)

    except Exception:
        db.rollback()
        raise

    return deposit


# ============================================================
# GET USER DEPOSITS
# ============================================================

def get_user_deposits(
    db: Session,
    user_id: int,
):
    return (
        db.query(Deposit)
        .filter(
            Deposit.user_id == user_id,
        )
        .order_by(
            Deposit.created_at.desc(),
        )
        .all()
    )


# ============================================================
# GET SINGLE USER DEPOSIT
# ============================================================

def get_user_deposit(
    db: Session,
    user_id: int,
    deposit_id: int,
):
    deposit = (
        db.query(Deposit)
        .filter(
            Deposit.id == deposit_id,
            Deposit.user_id == user_id,
        )
        .first()
    )

    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found.",
        )

    return deposit