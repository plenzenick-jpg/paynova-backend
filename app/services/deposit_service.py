from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.deposit import Deposit
from app.models.system_setting import SystemSettings
from app.models.user import User

from app.services.wallet_service import credit_wallet
from app.services.email_service import (
    send_user_deposit_approved_email,
    send_user_deposit_rejected_email,
)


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

    if not settings.deposits_enabled:
        return None

    if not settings.deposit_account_active:
        return None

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

    Wallet is NOT credited here.
    """

    amount = Decimal(str(amount))

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deposit amount must be greater than zero.",
        )

    settings = _get_settings(db)

    if not settings.deposits_enabled:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposits are currently disabled. "
                "Please try again later."
            ),
        )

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

    if not settings.deposit_account_active:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Deposit account is currently unavailable. "
                "Please try again later."
            ),
        )

    if not settings.deposit_bank_name:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Deposit bank account is not configured.",
        )

    if not settings.deposit_account_name:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Deposit account name is not configured.",
        )

    if not settings.deposit_account_number:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Deposit account number is not configured.",
        )

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    reference = (
        f"PN-DEP-{uuid4().hex[:16].upper()}"
    )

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

    try:
        db.commit()
        db.refresh(deposit)

    except Exception:
        db.rollback()
        raise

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
    User confirms that payment has been made.

    This does NOT credit the wallet.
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
            detail="This deposit can no longer be confirmed.",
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
    deposit.status = "PAYMENT_CONFIRMED"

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


# ============================================================
# GET DEPOSIT FOR ADMIN
# ============================================================

def get_deposit_for_admin(
    db: Session,
    deposit_id: int,
):
    deposit = (
        db.query(Deposit)
        .filter(
            Deposit.id == deposit_id,
        )
        .first()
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
    admin_id: int,
    admin_note: str | None = None,
):
    """
    Approve a confirmed deposit and credit the user's
    main wallet exactly once.
    """

    deposit = (
        db.query(Deposit)
        .filter(
            Deposit.id == deposit_id,
        )
        .with_for_update()
        .first()
    )

    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found.",
        )

    if deposit.status != "PAYMENT_CONFIRMED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Only payment-confirmed deposits "
                "can be approved."
            ),
        )

    user = (
        db.query(User)
        .filter(
            User.id == deposit.user_id,
        )
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit owner not found.",
        )

    try:
        # ----------------------------------------------------
        # CREDIT WALLET
        # ----------------------------------------------------

        credit_wallet(
            db=db,
            user_id=deposit.user_id,
            amount=Decimal(str(deposit.amount)),
            transaction_type="DEPOSIT",
            description=(
                f"Deposit approved: {deposit.reference}"
            ),
        )

        # ----------------------------------------------------
        # UPDATE DEPOSIT
        # ----------------------------------------------------

        deposit.status = "APPROVED"
        deposit.admin_note = (
            admin_note.strip()
            if admin_note
            else None
        )
        deposit.reviewed_at = datetime.utcnow()
        deposit.reviewed_by = admin_id

        db.commit()
        db.refresh(deposit)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # USER EMAIL
    # --------------------------------------------------------

    try:
        send_user_deposit_approved_email(
            user_email=user.email,
            first_name=user.first_name,
            amount=deposit.amount,
            deposit_reference=deposit.reference,
        )
    except Exception:
        # Email failure must never undo a successful approval.
        pass

    return deposit


# ============================================================
# REJECT DEPOSIT
# ============================================================

def reject_deposit(
    db: Session,
    deposit_id: int,
    admin_id: int,
    admin_note: str | None = None,
):
    """
    Reject a payment-confirmed deposit.

    No wallet credit is performed.
    """

    deposit = (
        db.query(Deposit)
        .filter(
            Deposit.id == deposit_id,
        )
        .with_for_update()
        .first()
    )

    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found.",
        )

    if deposit.status != "PAYMENT_CONFIRMED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Only payment-confirmed deposits "
                "can be rejected."
            ),
        )

    user = (
        db.query(User)
        .filter(
            User.id == deposit.user_id,
        )
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit owner not found.",
        )

    note = (
        admin_note.strip()
        if admin_note
        else None
    )

    try:
        deposit.status = "REJECTED"
        deposit.admin_note = note
        deposit.reviewed_at = datetime.utcnow()
        deposit.reviewed_by = admin_id

        db.commit()
        db.refresh(deposit)

    except Exception:
        db.rollback()
        raise

    # --------------------------------------------------------
    # USER EMAIL
    # --------------------------------------------------------

    try:
        send_user_deposit_rejected_email(
            user_email=user.email,
            first_name=user.first_name,
            amount=deposit.amount,
            deposit_reference=deposit.reference,
            reason=note or "The deposit was rejected.",
        )
    except Exception:
        pass

    return deposit