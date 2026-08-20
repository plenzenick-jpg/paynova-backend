from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.deposit import Deposit
from app.models.system_setting import SystemSetting
from app.services.wallet_service import (
    credit_wallet,
    create_transaction_reference,
)
from app.services.email_service import (
    send_deposit_created_email,
    send_deposit_approved_email,
    send_deposit_rejected_email,
)
from app.services.admin_alert_service import (
    send_admin_new_deposit_alert,
    send_admin_deposit_confirmed_alert,
    send_admin_deposit_approved_alert,
    send_admin_deposit_rejected_alert,
)

# ============================================================
# CONSTANTS
# ============================================================

MINIMUM_DEPOSIT = Decimal("700.00")

DEPOSIT_ACCOUNT_KEYS = {
    "bank_name": "deposit_bank_name",
    "account_name": "deposit_account_name",
    "account_number": "deposit_account_number",
    "instructions": "deposit_instructions",
    "enabled": "deposit_enabled",
}


# ============================================================
# HELPERS
# ============================================================

def generate_deposit_reference() -> str:
    return f"PN-DEP-{uuid4().hex[:16].upper()}"


def get_system_setting(
    db: Session,
    key: str,
):
    return db.scalar(
        select(SystemSetting).where(
            SystemSetting.key == key
        )
    )


def get_setting_value(
    db: Session,
    key: str,
    default: str | None = None,
):
    setting = get_system_setting(
        db=db,
        key=key,
    )

    if not setting or not setting.is_active:
        return default

    return setting.value


# ============================================================
# DEPOSIT ACCOUNT
# ============================================================

def get_deposit_account(
    db: Session,
):
    """
    Return the bank account configured by the admin
    for user deposits.
    """

    enabled = get_setting_value(
        db=db,
        key=DEPOSIT_ACCOUNT_KEYS["enabled"],
        default="true",
    )

    if enabled.lower() != "true":
        raise HTTPException(
            status_code=503,
            detail="Deposits are currently unavailable.",
        )

    bank_name = get_setting_value(
        db=db,
        key=DEPOSIT_ACCOUNT_KEYS["bank_name"],
    )

    account_name = get_setting_value(
        db=db,
        key=DEPOSIT_ACCOUNT_KEYS["account_name"],
    )

    account_number = get_setting_value(
        db=db,
        key=DEPOSIT_ACCOUNT_KEYS["account_number"],
    )

    instructions = get_setting_value(
        db=db,
        key=DEPOSIT_ACCOUNT_KEYS["instructions"],
    )

    if not bank_name or not account_name or not account_number:
        raise HTTPException(
            status_code=503,
            detail="Deposit account has not been configured.",
        )

    return {
        "bank_name": bank_name,
        "account_name": account_name,
        "account_number": account_number,
        "instructions": instructions,
    }

def get_deposit_for_admin(
    db: Session,
    deposit_id: int,
):
    deposit = db.scalar(
        select(Deposit).where(
            Deposit.id == deposit_id
        )
    )

    if not deposit:
        raise HTTPException(
            status_code=404,
            detail="Deposit not found.",
        )

    return deposit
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

    Creating a deposit DOES NOT credit the wallet.
    """

    amount = Decimal(str(amount))

    # ---------------------------------------------------------
    # MINIMUM DEPOSIT
    # ---------------------------------------------------------

    if amount < MINIMUM_DEPOSIT:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Minimum deposit is ₦700.00.",
                "minimum_deposit": "700.00",
            },
        )

    # ---------------------------------------------------------
    # CHECK DEPOSIT ACCOUNT
    # ---------------------------------------------------------

    account = get_deposit_account(
        db=db,
    )

    # ---------------------------------------------------------
    # CREATE DEPOSIT
    # ---------------------------------------------------------

    deposit = Deposit(
        user_id=user_id,
        amount=amount,
        status="PENDING",
        reference=generate_deposit_reference(),
        payment_method="BANK_TRANSFER",

        # Snapshot the account used for this deposit.
        destination_account_name=(
            account["account_name"]
        ),
        destination_account_number=(
            account["account_number"]
        ),
        destination_bank_name=(
            account["bank_name"]
        ),
    )

    db.add(deposit)
    db.commit()
    db.refresh(deposit)
    send_admin_new_deposit_alert(
        db=db,
        deposit=deposit,
    )
# ---------------------------------------------------------
# SEND DEPOSIT CREATED EMAIL
# ---------------------------------------------------------

    user = db.get(User, user_id)

    if user and user.email:
        send_deposit_created_email(
            to_email=user.email,
            amount=deposit.amount,
            deposit_reference=deposit.reference,
        )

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
    User confirms that they have transferred the money.

    This does NOT approve or credit the deposit.
    """

    deposit = db.scalar(
        select(Deposit).where(
            Deposit.id == deposit_id,
            Deposit.user_id == user_id,
        )
    )

    if not deposit:
        raise HTTPException(
            status_code=404,
            detail="Deposit not found.",
        )

    if deposit.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="This deposit can no longer be confirmed.",
        )

    payment_reference = payment_reference.strip()

    if not payment_reference:
        raise HTTPException(
            status_code=400,
            detail="Payment reference is required.",
        )

    deposit.payment_reference = payment_reference

    db.commit()
    db.refresh(deposit)

    send_admin_deposit_confirmed_alert(
        db=db,
        deposit=deposit,
    )

    return deposit

# ============================================================
# GET USER DEPOSITS
# ============================================================

def get_user_deposits(
    db: Session,
    user_id: int,
):
    statement = (
        select(Deposit)
        .where(
            Deposit.user_id == user_id
        )
        .order_by(
            Deposit.created_at.desc()
        )
    )

    return db.scalars(statement).all()


# ============================================================
# GET SINGLE USER DEPOSIT
# ============================================================

def get_user_deposit(
    db: Session,
    user_id: int,
    deposit_id: int,
):
    deposit = db.scalar(
        select(Deposit).where(
            Deposit.id == deposit_id,
            Deposit.user_id == user_id,
        )
    )

    if not deposit:
        raise HTTPException(
            status_code=404,
            detail="Deposit not found.",
        )

    return deposit


# ============================================================
# APPROVE DEPOSIT
# ============================================================

def approve_deposit(
    db: Session,
    deposit_id: int,
    admin_note: str | None = None,
):
    """
    Approve a pending deposit and credit the user's MAIN wallet.

    This operation is intentionally kept inside one database
    transaction.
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
            status_code=404,
            detail="Deposit not found.",
        )

    if deposit.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Deposit has already been "
                f"{deposit.status.lower()}."
            ),
        )

    if not deposit.payment_reference:
        raise HTTPException(
            status_code=400,
            detail=(
                "Deposit cannot be approved "
                "until payment is confirmed."
            ),
        )

    # ---------------------------------------------------------
    # CREDIT MAIN WALLET
    # ---------------------------------------------------------

    wallet, transaction = credit_wallet(
        db=db,
        user_id=deposit.user_id,
        amount=Decimal(str(deposit.amount)),
        transaction_type="DEPOSIT",
        description=(
            f"Wallet deposit "
            f"{deposit.reference}"
        ),
    )

# ---------------------------------------------------------
# UPDATE DEPOSIT
# ---------------------------------------------------------

    now = datetime.utcnow()

    deposit.status = "APPROVED"
    deposit.approved_at = now
    deposit.admin_note = admin_note
    deposit.transaction_reference = (
        transaction.reference
    )

    db.commit()
    db.refresh(deposit)
    send_admin_deposit_approved_alert(
        db=db,
        deposit=deposit,
    )
    db.refresh(wallet)

# ---------------------------------------------------------
# SEND APPROVAL EMAIL
# ---------------------------------------------------------

    user = db.get(
        User,
        deposit.user_id,
    )

    if user and user.email:
        send_deposit_approved_email(
            to_email=user.email,
            amount=deposit.amount,
            deposit_reference=deposit.reference,
            balance_after=wallet.available_balance,
        )

    return deposit

# ============================================================
# REJECT DEPOSIT
# ============================================================

def reject_deposit(
    db: Session,
    deposit_id: int,
    rejection_reason: str,
    admin_note: str | None = None,
):
    """
    Reject a pending deposit.

    A rejected deposit NEVER credits the wallet.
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
            status_code=404,
            detail="Deposit not found.",
        )

    if deposit.status != "PENDING":
        raise HTTPException(
            status_code=400,
            detail=(
                f"Deposit has already been "
                f"{deposit.status.lower()}."
            ),
        )

    rejection_reason = rejection_reason.strip()

    if not rejection_reason:
        raise HTTPException(
            status_code=400,
            detail="Rejection reason is required.",
        )

    deposit.status = "REJECTED"
    deposit.rejection_reason = rejection_reason
    deposit.admin_note = admin_note
    deposit.rejected_at = datetime.utcnow()

    db.commit()
    db.refresh(deposit)
    send_admin_deposit_rejected_alert(
        db=db,
        deposit=deposit,
    )

# ---------------------------------------------------------
# SEND REJECTION EMAIL
# ---------------------------------------------------------

    user = db.get(
        User,
        deposit.user_id,
    )

    if user and user.email:
        send_deposit_rejected_email(
            to_email=user.email,
            amount=deposit.amount,
            deposit_reference=deposit.reference,
            reason=rejection_reason,
        )

    return deposit
