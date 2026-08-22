from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)


# ============================================================
# SYSTEM SETTINGS RESPONSE
# ============================================================

class SystemSettingsResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    # --------------------------------------------------------
    # GENERAL APP
    # --------------------------------------------------------

    site_name: str

    support_email: EmailStr | None = None

    support_phone: str | None = None

    # --------------------------------------------------------
    # MAINTENANCE
    # --------------------------------------------------------

    maintenance: bool

    maintenance_message: str | None = None

    # --------------------------------------------------------
    # USER ACCESS
    # --------------------------------------------------------

    registration_enabled: bool

    email_verification_required: bool

    # --------------------------------------------------------
    # DEPOSITS
    # --------------------------------------------------------

    deposits_enabled: bool

    deposit_account_active: bool

    deposit_bank_name: str | None = None

    deposit_account_name: str | None = None

    deposit_account_number: str | None = None

    minimum_deposit: Decimal

    # --------------------------------------------------------
    # WITHDRAWALS
    # --------------------------------------------------------

    withdrawals_enabled: bool

    minimum_withdrawal: Decimal

    # --------------------------------------------------------
    # INVESTMENTS
    # --------------------------------------------------------

    investments_enabled: bool

    # --------------------------------------------------------
    # TASK WALLET
    # --------------------------------------------------------

    tasks_enabled: bool

    # --------------------------------------------------------
    # REFERRALS
    # --------------------------------------------------------

    referrals_enabled: bool

    # --------------------------------------------------------
    # SIGNUP BONUS
    # --------------------------------------------------------

    signup_bonus_enabled: bool

    signup_bonus_amount: Decimal

    # --------------------------------------------------------
    # AUDIT
    # --------------------------------------------------------

    updated_by: int | None = None

    created_at: datetime

    updated_at: datetime


# ============================================================
# UPDATE SETTINGS REQUEST
# ============================================================

class SystemSettingsUpdateRequest(BaseModel):
    """
    Partial update request.

    Every field is optional so the admin can update only
    the settings they changed.
    """

    # --------------------------------------------------------
    # GENERAL APP
    # --------------------------------------------------------

    site_name: str | None = Field(
        default=None,
        max_length=150,
    )

    support_email: EmailStr | None = None

    support_phone: str | None = Field(
        default=None,
        max_length=50,
    )

    # --------------------------------------------------------
    # MAINTENANCE
    # --------------------------------------------------------

    maintenance: bool | None = None

    maintenance_message: str | None = Field(
        default=None,
        max_length=5000,
    )

    # --------------------------------------------------------
    # USER ACCESS
    # --------------------------------------------------------

    registration_enabled: bool | None = None

    email_verification_required: bool | None = None

    # --------------------------------------------------------
    # DEPOSITS
    # --------------------------------------------------------

    deposits_enabled: bool | None = None

    deposit_account_active: bool | None = None

    deposit_bank_name: str | None = Field(
        default=None,
        max_length=150,
    )

    deposit_account_name: str | None = Field(
        default=None,
        max_length=150,
    )

    deposit_account_number: str | None = Field(
        default=None,
        max_length=50,
    )

    minimum_deposit: Decimal | None = Field(
        default=None,
        gt=0,
    )

    # --------------------------------------------------------
    # WITHDRAWALS
    # --------------------------------------------------------

    withdrawals_enabled: bool | None = None

    minimum_withdrawal: Decimal | None = Field(
        default=None,
        gt=0,
    )

    # --------------------------------------------------------
    # INVESTMENTS
    # --------------------------------------------------------

    investments_enabled: bool | None = None

    # --------------------------------------------------------
    # TASK WALLET
    # --------------------------------------------------------

    tasks_enabled: bool | None = None

    # --------------------------------------------------------
    # REFERRALS
    # --------------------------------------------------------

    referrals_enabled: bool | None = None

    # --------------------------------------------------------
    # SIGNUP BONUS
    # --------------------------------------------------------

    signup_bonus_enabled: bool | None = None

    signup_bonus_amount: Decimal | None = Field(
        default=None,
        gt=0,
    )

# ============================================================
# UPDATE SETTINGS RESPONSE
# ============================================================

class SystemSettingsUpdateResponse(BaseModel):
    message: str
    settings: SystemSettingsResponse