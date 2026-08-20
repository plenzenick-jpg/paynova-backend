from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.models.wallet import Wallet

from app.services.wallet_service import credit_wallet
from app.services.referral_service import (
    generate_referral_code,
    create_referral,
)
from app.services.admin_alert_service import (
    send_admin_new_user_alert,
)


# ============================================================
# GET USER BY EMAIL
# ============================================================

def get_user_by_email(
    db: Session,
    email: str,
):
    statement = select(User).where(
        User.email == email.lower()
    )

    return db.scalar(statement)


# ============================================================
# CREATE USER
# ============================================================

def create_user(
    db: Session,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    referral_code: str | None = None,
):
    # --------------------------------------------------------
    # NORMALIZE REFERRAL CODE
    # --------------------------------------------------------

    if referral_code:
        referral_code = referral_code.strip().upper()

    # --------------------------------------------------------
    # VALIDATE REFERRAL CODE
    # --------------------------------------------------------

    if referral_code:

        referrer = db.scalar(
            select(User).where(
                User.referral_code == referral_code
            )
        )

        if not referrer:
            raise ValueError(
                "Invalid referral code."
            )

    # --------------------------------------------------------
    # CREATE USER
    # --------------------------------------------------------

    user = User(
        email=email.lower(),
        password_hash=hash_password(password),
        first_name=first_name,
        last_name=last_name,
        role="USER",
    )

    db.add(user)
    db.flush()

    # --------------------------------------------------------
    # GENERATE USER'S OWN REFERRAL CODE
    # --------------------------------------------------------

    user.referral_code = generate_referral_code(
        db=db,
    )

    db.flush()

    # --------------------------------------------------------
    # CREATE WALLET
    # --------------------------------------------------------

    wallet = Wallet(
        user_id=user.id,
        main_balance=0,
        available_balance=0,
    )

    db.add(wallet)
    db.flush()

    # --------------------------------------------------------
    # SIGNUP BONUS
    # --------------------------------------------------------

    credit_wallet(
        db=db,
        user_id=user.id,
        amount=Decimal("500"),
        transaction_type="SIGNUP_BONUS",
        description="PayNova new user signup bonus",
    )

    # --------------------------------------------------------
    # CREATE REFERRAL
    # --------------------------------------------------------

    if referral_code:

        create_referral(
            db=db,
            referred_user_id=user.id,
            referral_code=referral_code,
        )

    # --------------------------------------------------------
    # RETURN USER
    # --------------------------------------------------------

    db.refresh(user)

    send_admin_new_user_alert(
        db=db,
        user=user,
    )

    return user


# ============================================================
# AUTHENTICATE USER
# ============================================================

def authenticate_user(
    db: Session,
    email: str,
    password: str,
):
    user = get_user_by_email(
        db,
        email,
    )

    if not user:
        return None

    if not verify_password(
        password,
        user.password_hash,
    ):
        return None

    if not user.is_active:
        return None

    return user