# app/services/user_settings_service.py

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.withdrawal_account import WithdrawalAccount


# ============================================================
# PROFILE
# ============================================================

def get_user_profile(
    db: Session,
    user_id: int,
) -> dict:
    user = db.scalar(
        select(User).where(
            User.id == user_id,
        )
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found.",
        )

    return serialize_profile(user)


def update_user_profile(
    db: Session,
    user: User,
    first_name: str,
    last_name: str,
) -> dict:
    first_name = first_name.strip()
    last_name = last_name.strip()

    if not first_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="First name is required.",
        )

    if not last_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Last name is required.",
        )

    user.first_name = first_name
    user.last_name = last_name

    db.commit()
    db.refresh(user)

    return serialize_profile(user)


def serialize_profile(
    user: User,
) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "telegram_username": getattr(
            user,
            "telegram_username",
            None,
        ),
        "telegram_connected": bool(
            getattr(
                user,
                "telegram_connected",
                False,
            )
        ),
        "is_verified": bool(
            getattr(
                user,
                "is_verified",
                False,
            )
        ),
    }


# ============================================================
# EMAIL
# ============================================================

def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:
    normalized_email = email.strip().lower()

    return db.scalar(
        select(User).where(
            User.email == normalized_email,
        )
    )


def is_email_available(
    db: Session,
    email: str,
    current_user_id: int,
) -> bool:
    normalized_email = email.strip().lower()

    existing_user = db.scalar(
        select(User).where(
            User.email == normalized_email,
            User.id != current_user_id,
        )
    )

    return existing_user is None


# ============================================================
# NOTIFICATION PREFERENCES
# ============================================================

def get_notification_preferences(
    db: Session,
    user_id: int,
) -> dict:
    user = db.scalar(
        select(User).where(
            User.id == user_id,
        )
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found.",
        )

    return {
        "emailNotifications": bool(
            getattr(
                user,
                "email_notifications",
                True,
            )
        ),
        "transactionAlerts": bool(
            getattr(
                user,
                "transaction_alerts",
                True,
            )
        ),
        "securityAlerts": bool(
            getattr(
                user,
                "security_alerts",
                True,
            )
        ),
        "taskNotifications": bool(
            getattr(
                user,
                "task_notifications",
                True,
            )
        ),
    }


def update_notification_preferences(
    db: Session,
    user_id: int,
    *,
    email_notifications: bool,
    transaction_alerts: bool,
    security_alerts: bool,
    task_notifications: bool,
) -> dict:
    user = db.scalar(
        select(User).where(
            User.id == user_id,
        )
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found.",
        )

    user.email_notifications = email_notifications
    user.transaction_alerts = transaction_alerts
    user.security_alerts = security_alerts
    user.task_notifications = task_notifications

    db.commit()
    db.refresh(user)

    return {
        "emailNotifications": user.email_notifications,
        "transactionAlerts": user.transaction_alerts,
        "securityAlerts": user.security_alerts,
        "taskNotifications": user.task_notifications,
    }


# ============================================================
# WITHDRAWAL ACCOUNT
# ============================================================

def get_withdrawal_account(
    db: Session,
    user_id: int,
) -> WithdrawalAccount | None:
    return db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id,
            WithdrawalAccount.is_active.is_(True),
        )
    )


def create_withdrawal_account(
    db: Session,
    user_id: int,
    *,
    account_name: str,
    account_number: str,
    bank_name: str,
    bank_code: str | None = None,
) -> WithdrawalAccount:
    account_name = account_name.strip()
    account_number = account_number.strip()
    bank_name = bank_name.strip()
    bank_code = (
        bank_code.strip()
        if bank_code
        else None
    )

    if not account_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account name is required.",
        )

    if not account_number:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account number is required.",
        )

    if not account_number.isdigit():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account number must contain only digits.",
        )

    if not bank_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bank name is required.",
        )

    existing = db.scalar(
        select(WithdrawalAccount).where(
            WithdrawalAccount.user_id == user_id,
            WithdrawalAccount.is_active.is_(True),
        )
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A withdrawal account already exists. Update the existing account instead.",
        )

    account = WithdrawalAccount(
        user_id=user_id,
        account_name=account_name,
        account_number=account_number,
        bank_name=bank_name,
        bank_code=bank_code,
        is_verified=False,
        is_active=True,
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


def update_withdrawal_account(
    db: Session,
    user_id: int,
    *,
    account_name: str | None = None,
    account_number: str | None = None,
    bank_name: str | None = None,
    bank_code: str | None = None,
) -> WithdrawalAccount:
    account = get_withdrawal_account(
        db=db,
        user_id=user_id,
    )

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Withdrawal account not found.",
        )

    if account_name is not None:
        account_name = account_name.strip()

        if not account_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account name cannot be empty.",
            )

        account.account_name = account_name

    if account_number is not None:
        account_number = account_number.strip()

        if not account_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account number cannot be empty.",
            )

        if not account_number.isdigit():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account number must contain only digits.",
            )

        account.account_number = account_number

    if bank_name is not None:
        bank_name = bank_name.strip()

        if not bank_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bank name cannot be empty.",
            )

        account.bank_name = bank_name

    if bank_code is not None:
        account.bank_code = bank_code.strip() or None

    # Changing payout details should invalidate
    # any previous verification state.
    account.is_verified = False

    db.commit()
    db.refresh(account)

    return account


def delete_withdrawal_account(
    db: Session,
    user_id: int,
) -> None:
    account = get_withdrawal_account(
        db=db,
        user_id=user_id,
    )

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Withdrawal account not found.",
        )

    account.is_active = False
    account.is_verified = False

    db.commit()


# ============================================================
# COMPLETE USER SETTINGS
# ============================================================

def get_user_settings(
    db: Session,
    user_id: int,
) -> dict:
    user = db.scalar(
        select(User).where(
            User.id == user_id,
        )
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found.",
        )

    return {
        "profile": serialize_profile(user),
        "withdrawal_account": get_withdrawal_account(
            db=db,
            user_id=user_id,
        ),
        "notifications": get_notification_preferences(
            db=db,
            user_id=user_id,
        ),
    }