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


# ============================================================
# GET USER BY EMAIL
# ============================================================

def get_user_by_email(
    db: Session,
    email: str,
):
    """
    Retrieve a user by email address.
    """

    email = email.strip().lower()

    statement = select(User).where(
        User.email == email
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
    """
    Create a new PayNova user.

    This function:
    - Creates the user
    - Generates a referral code
    - Creates the user's wallet
    - Gives the signup bonus
    - Creates the referral relationship

    The database transaction is committed by the caller.
    Admin email notifications should therefore be sent
    after the transaction has successfully committed.
    """

    # --------------------------------------------------------
    # NORMALIZE INPUT
    # --------------------------------------------------------

    email = email.strip().lower()
    first_name = first_name.strip()
    last_name = last_name.strip()

    if referral_code:
        referral_code = referral_code.strip().upper()

    # --------------------------------------------------------
    # CHECK EXISTING USER
    # --------------------------------------------------------

    existing_user = get_user_by_email(
        db=db,
        email=email,
    )

    if existing_user:
        raise ValueError(
            "A user with this email already exists."
        )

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
        email=email,
        password_hash=hash_password(password),
        first_name=first_name,
        last_name=last_name,
        role="USER",
    )

    db.add(user)

    # Generate user ID without committing yet.
    db.flush()

    # --------------------------------------------------------
    # GENERATE USER REFERRAL CODE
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
        main_balance=Decimal("0.00"),
        available_balance=Decimal("0.00"),
    )

    db.add(wallet)

    db.flush()

    # --------------------------------------------------------
    # SIGNUP BONUS
    # --------------------------------------------------------

    credit_wallet(
        db=db,
        user_id=user.id,
        amount=Decimal("500.00"),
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
    # REFRESH USER
    # --------------------------------------------------------

    db.refresh(user)

    # --------------------------------------------------------
    # RETURN USER
    # --------------------------------------------------------

    return user


# ============================================================
# AUTHENTICATE USER
# ============================================================

def authenticate_user(
    db: Session,
    email: str,
    password: str,
):
    """
    Authenticate a user.

    Returns:
        User object when authentication succeeds.
        None when authentication fails.
    """

    user = get_user_by_email(
        db=db,
        email=email,
    )

    if not user:
        return None

    # --------------------------------------------------------
    # VERIFY PASSWORD
    # --------------------------------------------------------

    if not verify_password(
        password,
        user.password_hash,
    ):
        return None

    # --------------------------------------------------------
    # CHECK ACCOUNT STATUS
    # --------------------------------------------------------

    if not user.is_active:
        return None

    return user