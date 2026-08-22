from decimal import Decimal, InvalidOperation

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSettings
from app.schemas.system_settings import (
    SystemSettingsUpdateRequest,
)


# ============================================================
# GET SETTINGS
# ============================================================

def get_system_settings(
    db: Session,
) -> SystemSettings:
    """
    Return PayNova's single system-settings record.

    If no settings record exists yet, create the default
    configuration automatically.
    """

    settings = (
        db.query(SystemSettings)
        .order_by(SystemSettings.id.asc())
        .first()
    )

    if settings:
        return settings

    settings = SystemSettings(
        # ----------------------------------------------------
        # GENERAL
        # ----------------------------------------------------
        site_name="PayNova",
        support_email=None,
        support_phone=None,

        # ----------------------------------------------------
        # MAINTENANCE
        # ----------------------------------------------------
        maintenance=False,
        maintenance_message=None,

        # ----------------------------------------------------
        # USER ACCESS
        # ----------------------------------------------------
        registration_enabled=True,
        email_verification_required=False,

        # ----------------------------------------------------
        # DEPOSITS
        # ----------------------------------------------------
        deposits_enabled=True,
        deposit_account_active=False,
        deposit_bank_name=None,
        deposit_account_name=None,
        deposit_account_number=None,
        minimum_deposit=100.00,

        # ----------------------------------------------------
        # WITHDRAWALS
        # ----------------------------------------------------
        withdrawals_enabled=True,
        minimum_withdrawal=7500.00,

        # ----------------------------------------------------
        # INVESTMENTS
        # ----------------------------------------------------
        investments_enabled=True,

        # ----------------------------------------------------
        # TASK WALLET
        # ----------------------------------------------------
        tasks_enabled=True,

        # ----------------------------------------------------
        # REFERRALS
        # ----------------------------------------------------
        referrals_enabled=True,

        # ----------------------------------------------------
        # SIGNUP BONUS
        # ----------------------------------------------------
        signup_bonus_enabled=True,
        signup_bonus_amount=500.00,

        updated_by=None,
    )

    db.add(settings)

    try:
        db.commit()
        db.refresh(settings)

    except Exception:
        db.rollback()
        raise

    return settings


# ============================================================
# DECIMAL VALIDATION
# ============================================================

def _positive_decimal(
    value,
    field_name: str,
) -> Decimal:
    """
    Convert a value to Decimal and make sure it is positive.
    """

    try:
        amount = Decimal(str(value))
    except (
        InvalidOperation,
        TypeError,
        ValueError,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"{field_name} must be a valid "
                "numeric value."
            ),
        )

    if amount <= Decimal("0.00"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"{field_name} must be greater "
                "than zero."
            ),
        )

    return amount


# ============================================================
# UPDATE SETTINGS
# ============================================================

def update_system_settings(
    db: Session,
    data: SystemSettingsUpdateRequest,
    admin_user_id: int | None = None,
) -> SystemSettings:
    """
    Update PayNova's global system settings.

    Only fields supplied by the administrator are changed.
    """

    settings = get_system_settings(db)

    update_data = data.model_dump(
        exclude_unset=True,
    )

    # ========================================================
    # GENERAL APP SETTINGS
    # ========================================================

    if "site_name" in update_data:
        site_name = update_data["site_name"]

        if site_name is None or not str(site_name).strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Site name cannot be empty.",
            )

        settings.site_name = str(
            site_name
        ).strip()

    if "support_email" in update_data:
        email = update_data["support_email"]

        settings.support_email = (
            str(email).strip()
            if email
            else None
        )

    if "support_phone" in update_data:
        phone = update_data["support_phone"]

        settings.support_phone = (
            str(phone).strip()
            if phone
            else None
        )

    # ========================================================
    # MAINTENANCE MODE
    # ========================================================

    if "maintenance" in update_data:
        settings.maintenance = bool(
            update_data["maintenance"]
        )

    if "maintenance_message" in update_data:
        message = update_data[
            "maintenance_message"
        ]

        settings.maintenance_message = (
            str(message).strip()
            if message
            else None
        )

    # ========================================================
    # USER ACCESS
    # ========================================================

    if "registration_enabled" in update_data:
        settings.registration_enabled = bool(
            update_data[
                "registration_enabled"
            ]
        )

    if "email_verification_required" in update_data:
        settings.email_verification_required = bool(
            update_data[
                "email_verification_required"
            ]
        )

    # ========================================================
    # DEPOSITS
    # ========================================================

    if "deposits_enabled" in update_data:
        settings.deposits_enabled = bool(
            update_data[
                "deposits_enabled"
            ]
        )

    # --------------------------------------------------------
    # Deposit bank
    # --------------------------------------------------------

    if "deposit_bank_name" in update_data:
        bank_name = update_data[
            "deposit_bank_name"
        ]

        settings.deposit_bank_name = (
            str(bank_name).strip()
            if bank_name
            else None
        )

    # --------------------------------------------------------
    # Deposit account name
    # --------------------------------------------------------

    if "deposit_account_name" in update_data:
        account_name = update_data[
            "deposit_account_name"
        ]

        settings.deposit_account_name = (
            str(account_name).strip()
            if account_name
            else None
        )

    # --------------------------------------------------------
    # Deposit account number
    # --------------------------------------------------------

    if "deposit_account_number" in update_data:
        account_number = update_data[
            "deposit_account_number"
        ]

        settings.deposit_account_number = (
            str(account_number).strip()
            if account_number
            else None
        )

    # --------------------------------------------------------
    # Minimum deposit
    # --------------------------------------------------------

    if "minimum_deposit" in update_data:
        minimum_deposit = _positive_decimal(
            update_data["minimum_deposit"],
            "Minimum deposit",
        )

        settings.minimum_deposit = float(
            minimum_deposit
        )

    # --------------------------------------------------------
    # Deposit account activation
    # --------------------------------------------------------

    if "deposit_account_active" in update_data:
        active = bool(
            update_data[
                "deposit_account_active"
            ]
        )

        if active:
            bank_name = (
                update_data.get(
                    "deposit_bank_name",
                    settings.deposit_bank_name,
                )
            )

            account_name = (
                update_data.get(
                    "deposit_account_name",
                    settings.deposit_account_name,
                )
            )

            account_number = (
                update_data.get(
                    "deposit_account_number",
                    settings.deposit_account_number,
                )
            )

            if not bank_name or not str(
                bank_name
            ).strip():
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Deposit bank name is required "
                        "before activating the account."
                    ),
                )

            if not account_name or not str(
                account_name
            ).strip():
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Deposit account name is required "
                        "before activating the account."
                    ),
                )

            if not account_number or not str(
                account_number
            ).strip():
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Deposit account number is required "
                        "before activating the account."
                    ),
                )

        settings.deposit_account_active = active

    # ========================================================
    # WITHDRAWALS
    # ========================================================

    if "withdrawals_enabled" in update_data:
        settings.withdrawals_enabled = bool(
            update_data[
                "withdrawals_enabled"
            ]
        )

    if "minimum_withdrawal" in update_data:
        minimum_withdrawal = _positive_decimal(
            update_data[
                "minimum_withdrawal"
            ],
            "Minimum withdrawal",
        )

        settings.minimum_withdrawal = float(
            minimum_withdrawal
        )

    # ========================================================
    # INVESTMENTS
    # ========================================================

    if "investments_enabled" in update_data:
        settings.investments_enabled = bool(
            update_data[
                "investments_enabled"
            ]
        )

    # ========================================================
    # TASK WALLET
    # ========================================================

    if "tasks_enabled" in update_data:
        settings.tasks_enabled = bool(
            update_data[
                "tasks_enabled"
            ]
        )

    # ========================================================
    # REFERRALS
    # ========================================================

    if "referrals_enabled" in update_data:
        settings.referrals_enabled = bool(
            update_data[
                "referrals_enabled"
            ]
        )

    # ========================================================
    # SIGNUP BONUS
    # ========================================================

    if "signup_bonus_enabled" in update_data:
        settings.signup_bonus_enabled = bool(
            update_data[
                "signup_bonus_enabled"
            ]
        )

    if "signup_bonus_amount" in update_data:
        signup_bonus = _positive_decimal(
            update_data[
                "signup_bonus_amount"
            ],
            "Signup bonus",
        )

        settings.signup_bonus_amount = float(
            signup_bonus
        )

    # ========================================================
    # AUDIT
    # ========================================================

    if admin_user_id is not None:
        settings.updated_by = admin_user_id

    # ========================================================
    # SAVE
    # ========================================================

    try:
        db.commit()
        db.refresh(settings)

    except Exception:
        db.rollback()
        raise

    return settings

def initialize_default_settings(
    db: Session,
) -> SystemSettings:
    """
    Ensure the PayNova system settings record exists.
    """

    return get_system_settings(db=db)