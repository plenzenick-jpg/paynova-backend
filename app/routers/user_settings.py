from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.profile import (
    ProfileResponse,
    ProfileUpdateRequest,
    ProfileUpdateResponse,
)

from app.services.user_settings_service import (
    get_user_profile,
    update_user_profile,
    get_notification_preferences,
    update_notification_preferences,
    get_withdrawal_account,
    create_withdrawal_account,
    update_withdrawal_account,
    delete_withdrawal_account,
)


router = APIRouter(
    tags=["User Settings"],
)


# ============================================================
# NOTIFICATION SCHEMAS
# ============================================================


class NotificationPreferencesResponse(BaseModel):
    emailNotifications: bool
    transactionAlerts: bool
    securityAlerts: bool
    taskNotifications: bool


class NotificationPreferencesUpdateRequest(BaseModel):
    emailNotifications: bool
    transactionAlerts: bool
    securityAlerts: bool
    taskNotifications: bool


# ============================================================
# WITHDRAWAL ACCOUNT SCHEMAS
# ============================================================


class WithdrawalAccountResponse(BaseModel):
    id: int
    account_name: str
    account_number: str
    bank_name: str
    bank_code: str | None = None
    is_verified: bool
    is_active: bool
    created_at: str
    updated_at: str

    model_config = {
        "from_attributes": True,
    }


class CreateWithdrawalAccountRequest(BaseModel):
    account_name: str = Field(
        min_length=2,
        max_length=150,
    )

    account_number: str = Field(
        min_length=6,
        max_length=50,
    )

    bank_name: str = Field(
        min_length=2,
        max_length=150,
    )

    bank_code: str | None = Field(
        default=None,
        max_length=50,
    )


class UpdateWithdrawalAccountRequest(BaseModel):
    account_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    account_number: str | None = Field(
        default=None,
        min_length=6,
        max_length=50,
    )

    bank_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    bank_code: str | None = Field(
        default=None,
        max_length=50,
    )


class WithdrawalAccountDeleteResponse(BaseModel):
    message: str


# ============================================================
# PROFILE
# ============================================================


@router.get(
    "/profile",
    response_model=ProfileResponse,
)
def get_profile(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_user_profile(
        db=db,
        user_id=current_user.id,
    )


@router.put(
    "/profile",
    response_model=ProfileUpdateResponse,
)
def update_profile(
    data: ProfileUpdateRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    profile = update_user_profile(
        db=db,
        user=current_user,
        first_name=data.first_name,
        last_name=data.last_name,
    )

    return {
        "message": "Profile updated successfully.",
        "profile": profile,
    }


# ============================================================
# NOTIFICATION PREFERENCES
# ============================================================


@router.get(
    "/settings/notifications",
    response_model=NotificationPreferencesResponse,
)
def get_user_notification_preferences(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_notification_preferences(
        db=db,
        user_id=current_user.id,
    )


@router.put(
    "/settings/notifications",
    response_model=NotificationPreferencesResponse,
)
def update_user_notification_preferences(
    data: NotificationPreferencesUpdateRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return update_notification_preferences(
        db=db,
        user_id=current_user.id,
        email_notifications=data.emailNotifications,
        transaction_alerts=data.transactionAlerts,
        security_alerts=data.securityAlerts,
        task_notifications=data.taskNotifications,
    )


# ============================================================
# WITHDRAWAL ACCOUNT
# ============================================================


@router.get(
    "/withdrawal-account/",
    response_model=WithdrawalAccountResponse | None,
)
def get_user_withdrawal_account(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return get_withdrawal_account(
        db=db,
        user_id=current_user.id,
    )


@router.post(
    "/withdrawal-account/",
    response_model=WithdrawalAccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user_withdrawal_account(
    data: CreateWithdrawalAccountRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return create_withdrawal_account(
        db=db,
        user_id=current_user.id,
        account_name=data.account_name,
        account_number=data.account_number,
        bank_name=data.bank_name,
        bank_code=data.bank_code,
    )


@router.put(
    "/withdrawal-account/",
    response_model=WithdrawalAccountResponse,
)
def update_user_withdrawal_account(
    data: UpdateWithdrawalAccountRequest,
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    return update_withdrawal_account(
        db=db,
        user_id=current_user.id,
        account_name=data.account_name,
        account_number=data.account_number,
        bank_name=data.bank_name,
        bank_code=data.bank_code,
    )


@router.delete(
    "/withdrawal-account/",
    response_model=WithdrawalAccountDeleteResponse,
)
def delete_user_withdrawal_account(
    current_user: User = Depends(
        get_current_user
    ),
    db: Session = Depends(get_db),
):
    delete_withdrawal_account(
        db=db,
        user_id=current_user.id,
    )

    return {
        "message": "Withdrawal account removed successfully.",
    }