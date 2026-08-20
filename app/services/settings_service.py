from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting


# ============================================================
# DEFAULT SYSTEM SETTINGS
# ============================================================

DEFAULT_SETTINGS = {
    # --------------------------------------------------------
    # GENERAL
    # --------------------------------------------------------

    "app_name": "PayNova",

    "app_description": (
        "PayNova is a digital platform for payments, "
        "tasks, investments and wallet services."
    ),

    # --------------------------------------------------------
    # MAINTENANCE
    # --------------------------------------------------------

    "maintenance_mode": "false",

    "maintenance_message": (
        "PayNova is currently under maintenance. "
        "Please check back shortly."
    ),

    # --------------------------------------------------------
    # REGISTRATION
    # --------------------------------------------------------

    "registration_enabled": "true",

    # --------------------------------------------------------
    # DEPOSITS
    # --------------------------------------------------------

    "deposit_enabled": "true",

    "deposit_bank_name": "",

    "deposit_account_name": "",

    "deposit_account_number": "",

    "deposit_instructions": (
        "Transfer the exact amount to the account provided "
        "and confirm your payment after completing the transfer."
    ),

    # --------------------------------------------------------
    # WITHDRAWALS
    # --------------------------------------------------------

    "withdrawals_enabled": "true",

    "withdrawal_message": (
        "Withdrawals are currently available."
    ),

    # --------------------------------------------------------
    # INVESTMENTS
    # --------------------------------------------------------

    "investments_enabled": "true",

    "investment_message": (
        "Investment plans are currently available."
    ),

    # --------------------------------------------------------
    # TASK MARKETPLACE
    # --------------------------------------------------------

    "tasks_enabled": "true",

    "task_message": (
        "Task marketplace is currently available."
    ),

    # --------------------------------------------------------
    # SUPPORT
    # --------------------------------------------------------

    "support_email": "",

    "support_phone": "",

    "support_whatsapp": "",

    "support_telegram": "",

    # --------------------------------------------------------
    # SOCIAL LINKS
    # --------------------------------------------------------

    "telegram_channel": "",

    "telegram_group": "",

    "instagram_url": "",

    "facebook_url": "",

    "twitter_url": "",

    "website_url": "",

    # --------------------------------------------------------
    # OTHER
    # --------------------------------------------------------

    "contact_address": "",

    "terms_url": "",

    "privacy_url": "",
}


# ============================================================
# GET SETTING
# ============================================================

def get_setting(
    db: Session,
    key: str,
    default: str | None = None,
):
    setting = db.scalar(
        select(SystemSetting).where(
            SystemSetting.key == key
        )
    )

    if not setting:
        return default

    if not setting.is_active:
        return default

    return setting.value


# ============================================================
# GET BOOLEAN SETTING
# ============================================================

def get_boolean_setting(
    db: Session,
    key: str,
    default: bool = False,
) -> bool:

    value = get_setting(
        db=db,
        key=key,
    )

    if value is None:
        return default

    return value.lower().strip() == "true"


# ============================================================
# CREATE / UPDATE SETTING
# ============================================================

def set_setting(
    db: Session,
    key: str,
    value: str,
):
    setting = db.scalar(
        select(SystemSetting).where(
            SystemSetting.key == key
        )
    )

    if setting:

        setting.value = value
        setting.is_active = True

    else:

        setting = SystemSetting(
            key=key,
            value=value,
            is_active=True,
        )

        db.add(setting)

    db.commit()
    db.refresh(setting)

    return setting


# ============================================================
# INITIALIZE DEFAULT SETTINGS
# ============================================================

def initialize_default_settings(
    db: Session,
):
    """
    Creates missing system settings.

    Existing settings are never overwritten.
    """

    created = []

    for key, value in DEFAULT_SETTINGS.items():

        existing = db.scalar(
            select(SystemSetting).where(
                SystemSetting.key == key
            )
        )

        if existing:
            continue

        setting = SystemSetting(
            key=key,
            value=value,
            is_active=True,
        )

        db.add(setting)

        created.append(key)

    db.commit()

    return created


# ============================================================
# GET ALL SETTINGS
# ============================================================

def get_all_settings(
    db: Session,
):
    statement = (
        select(SystemSetting)
        .order_by(
            SystemSetting.key.asc()
        )
    )

    return db.scalars(
        statement
    ).all()


# ============================================================
# GET PUBLIC SETTINGS
# ============================================================

def get_public_settings(
    db: Session,
):
    """
    Settings that are safe for the frontend/public application.

    Sensitive administrative configuration such as internal
    maintenance controls can be excluded or selectively exposed.
    """

    public_keys = {
        "app_name",
        "app_description",

        "maintenance_mode",
        "maintenance_message",

        "registration_enabled",

        "deposit_enabled",

        "withdrawals_enabled",
        "withdrawal_message",

        "investments_enabled",
        "investment_message",

        "tasks_enabled",
        "task_message",

        "support_email",
        "support_phone",
        "support_whatsapp",
        "support_telegram",

        "telegram_channel",
        "telegram_group",

        "instagram_url",
        "facebook_url",
        "twitter_url",
        "website_url",

        "contact_address",

        "terms_url",
        "privacy_url",
    }

    statement = (
        select(SystemSetting)
        .where(
            SystemSetting.key.in_(public_keys),
            SystemSetting.is_active.is_(True),
        )
        .order_by(
            SystemSetting.key.asc()
        )
    )

    settings = db.scalars(
        statement
    ).all()

    return {
        setting.key: setting.value
        for setting in settings
    }