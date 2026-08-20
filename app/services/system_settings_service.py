from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting


# ============================================================
# SETTING KEYS
# ============================================================

SETTING_KEYS = {
    # --------------------------------------------------------
    # MAINTENANCE
    # --------------------------------------------------------

    "maintenance_mode": "maintenance_mode",
    "maintenance_message": "maintenance_message",

    # --------------------------------------------------------
    # DEPOSITS
    # --------------------------------------------------------

    "deposit_enabled": "deposit_enabled",
    "deposit_bank_name": "deposit_bank_name",
    "deposit_account_name": "deposit_account_name",
    "deposit_account_number": "deposit_account_number",
    "deposit_instructions": "deposit_instructions",

    # --------------------------------------------------------
    # WITHDRAWALS
    # --------------------------------------------------------

    "withdrawal_enabled": "withdrawal_enabled",

    # --------------------------------------------------------
    # SUPPORT
    # --------------------------------------------------------

    "support_email": "support_email",
    "support_phone": "support_phone",
    "support_whatsapp": "support_whatsapp",
    "support_telegram": "support_telegram",

    # --------------------------------------------------------
    # SOCIAL LINKS
    # --------------------------------------------------------

    "telegram_link": "telegram_link",
    "whatsapp_link": "whatsapp_link",
    "facebook_link": "facebook_link",
    "instagram_link": "instagram_link",
    "tiktok_link": "tiktok_link",
    "twitter_link": "twitter_link",

    # --------------------------------------------------------
    # WEBSITE
    # --------------------------------------------------------

    "website_url": "website_url",

    # --------------------------------------------------------
    # GENERAL
    # --------------------------------------------------------

    "platform_name": "platform_name",
    "announcement": "announcement",
    "announcement_enabled": "announcement_enabled",
}


# ============================================================
# GET SETTING
# ============================================================

def get_setting(
    db: Session,
    key: str,
):
    return db.scalar(
        select(SystemSetting).where(
            SystemSetting.key == key
        )
    )


# ============================================================
# GET SETTING VALUE
# ============================================================

def get_setting_value(
    db: Session,
    key: str,
    default: str | None = None,
):
    setting = get_setting(
        db=db,
        key=key,
    )

    if not setting:
        return default

    if not setting.is_active:
        return default

    return setting.value


# ============================================================
# CREATE OR UPDATE SETTING
# ============================================================

def set_setting(
    db: Session,
    key: str,
    value: str,
    is_active: bool = True,
):
    setting = get_setting(
        db=db,
        key=key,
    )

    if setting:
        setting.value = value
        setting.is_active = is_active

    else:
        setting = SystemSetting(
            key=key,
            value=value,
            is_active=is_active,
        )

        db.add(setting)

    db.commit()
    db.refresh(setting)

    return setting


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
# DELETE SETTING
# ============================================================

def delete_setting(
    db: Session,
    key: str,
):
    setting = get_setting(
        db=db,
        key=key,
    )

    if not setting:
        raise HTTPException(
            status_code=404,
            detail="Setting not found.",
        )

    db.delete(setting)
    db.commit()

    return {
        "message": "Setting deleted successfully.",
    }


# ============================================================
# MAINTENANCE MODE
# ============================================================

def get_maintenance_status(
    db: Session,
):
    enabled = get_setting_value(
        db=db,
        key=SETTING_KEYS["maintenance_mode"],
        default="false",
    )

    message = get_setting_value(
        db=db,
        key=SETTING_KEYS["maintenance_message"],
        default=(
            "PayNova is currently under maintenance. "
            "Please try again later."
        ),
    )

    return {
        "enabled": enabled.lower() == "true",
        "message": message,
    }


def set_maintenance_mode(
    db: Session,
    enabled: bool,
    message: str | None = None,
):
    set_setting(
        db=db,
        key=SETTING_KEYS["maintenance_mode"],
        value=str(enabled).lower(),
    )

    if message is not None:
        set_setting(
            db=db,
            key=SETTING_KEYS["maintenance_message"],
            value=message.strip(),
        )

    return get_maintenance_status(
        db=db,
    )


# ============================================================
# DEPOSIT SETTINGS
# ============================================================

def update_deposit_settings(
    db: Session,
    enabled: bool,
    bank_name: str,
    account_name: str,
    account_number: str,
    instructions: str | None = None,
):
    if not bank_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Bank name is required.",
        )

    if not account_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Account name is required.",
        )

    if not account_number.strip():
        raise HTTPException(
            status_code=400,
            detail="Account number is required.",
        )

    set_setting(
        db=db,
        key=SETTING_KEYS["deposit_enabled"],
        value=str(enabled).lower(),
    )

    set_setting(
        db=db,
        key=SETTING_KEYS["deposit_bank_name"],
        value=bank_name.strip(),
    )

    set_setting(
        db=db,
        key=SETTING_KEYS["deposit_account_name"],
        value=account_name.strip(),
    )

    set_setting(
        db=db,
        key=SETTING_KEYS["deposit_account_number"],
        value=account_number.strip(),
    )

    set_setting(
        db=db,
        key=SETTING_KEYS["deposit_instructions"],
        value=(instructions or "").strip(),
    )

    return get_deposit_settings(
        db=db,
    )


def get_deposit_settings(
    db: Session,
):
    return {
        "enabled": (
            get_setting_value(
                db=db,
                key=SETTING_KEYS["deposit_enabled"],
                default="true",
            ).lower()
            == "true"
        ),
        "bank_name": get_setting_value(
            db=db,
            key=SETTING_KEYS["deposit_bank_name"],
        ),
        "account_name": get_setting_value(
            db=db,
            key=SETTING_KEYS["deposit_account_name"],
        ),
        "account_number": get_setting_value(
            db=db,
            key=SETTING_KEYS["deposit_account_number"],
        ),
        "instructions": get_setting_value(
            db=db,
            key=SETTING_KEYS["deposit_instructions"],
            default="",
        ),
    }


# ============================================================
# WITHDRAWAL SETTINGS
# ============================================================

def set_withdrawal_enabled(
    db: Session,
    enabled: bool,
):
    return set_setting(
        db=db,
        key=SETTING_KEYS["withdrawal_enabled"],
        value=str(enabled).lower(),
    )


def get_withdrawal_enabled(
    db: Session,
):
    return (
        get_setting_value(
            db=db,
            key=SETTING_KEYS["withdrawal_enabled"],
            default="true",
        ).lower()
        == "true"
    )


# ============================================================
# SUPPORT & SOCIAL SETTINGS
# ============================================================

def update_contact_settings(
    db: Session,
    support_email: str | None = None,
    support_phone: str | None = None,
    support_whatsapp: str | None = None,
    support_telegram: str | None = None,
):
    values = {
        "support_email": support_email,
        "support_phone": support_phone,
        "support_whatsapp": support_whatsapp,
        "support_telegram": support_telegram,
    }

    for name, value in values.items():

        if value is not None:

            set_setting(
                db=db,
                key=SETTING_KEYS[name],
                value=value.strip(),
            )

    return get_contact_settings(
        db=db,
    )


def get_contact_settings(
    db: Session,
):
    return {
        "support_email": get_setting_value(
            db=db,
            key=SETTING_KEYS["support_email"],
            default="",
        ),
        "support_phone": get_setting_value(
            db=db,
            key=SETTING_KEYS["support_phone"],
            default="",
        ),
        "support_whatsapp": get_setting_value(
            db=db,
            key=SETTING_KEYS["support_whatsapp"],
            default="",
        ),
        "support_telegram": get_setting_value(
            db=db,
            key=SETTING_KEYS["support_telegram"],
            default="",
        ),
    }


def update_social_links(
    db: Session,
    telegram_link: str | None = None,
    whatsapp_link: str | None = None,
    facebook_link: str | None = None,
    instagram_link: str | None = None,
    tiktok_link: str | None = None,
    twitter_link: str | None = None,
    website_url: str | None = None,
):
    values = {
        "telegram_link": telegram_link,
        "whatsapp_link": whatsapp_link,
        "facebook_link": facebook_link,
        "instagram_link": instagram_link,
        "tiktok_link": tiktok_link,
        "twitter_link": twitter_link,
        "website_url": website_url,
    }

    for name, value in values.items():

        if value is not None:

            set_setting(
                db=db,
                key=SETTING_KEYS[name],
                value=value.strip(),
            )

    return get_social_links(
        db=db,
    )


def get_social_links(
    db: Session,
):
    return {
        "telegram_link": get_setting_value(
            db=db,
            key=SETTING_KEYS["telegram_link"],
            default="",
        ),
        "whatsapp_link": get_setting_value(
            db=db,
            key=SETTING_KEYS["whatsapp_link"],
            default="",
        ),
        "facebook_link": get_setting_value(
            db=db,
            key=SETTING_KEYS["facebook_link"],
            default="",
        ),
        "instagram_link": get_setting_value(
            db=db,
            key=SETTING_KEYS["instagram_link"],
            default="",
        ),
        "tiktok_link": get_setting_value(
            db=db,
            key=SETTING_KEYS["tiktok_link"],
            default="",
        ),
        "twitter_link": get_setting_value(
            db=db,
            key=SETTING_KEYS["twitter_link"],
            default="",
        ),
        "website_url": get_setting_value(
            db=db,
            key=SETTING_KEYS["website_url"],
            default="",
        ),
    }


# ============================================================
# GENERAL SETTINGS
# ============================================================

def update_general_settings(
    db: Session,
    platform_name: str | None = None,
    announcement: str | None = None,
    announcement_enabled: bool | None = None,
):
    if platform_name is not None:
        set_setting(
            db=db,
            key=SETTING_KEYS["platform_name"],
            value=platform_name.strip(),
        )

    if announcement is not None:
        set_setting(
            db=db,
            key=SETTING_KEYS["announcement"],
            value=announcement.strip(),
        )

    if announcement_enabled is not None:
        set_setting(
            db=db,
            key=SETTING_KEYS["announcement_enabled"],
            value=str(
                announcement_enabled
            ).lower(),
        )

    return get_general_settings(
        db=db,
    )


def get_general_settings(
    db: Session,
):
    return {
        "platform_name": get_setting_value(
            db=db,
            key=SETTING_KEYS["platform_name"],
            default="PayNova",
        ),
        "announcement": get_setting_value(
            db=db,
            key=SETTING_KEYS["announcement"],
            default="",
        ),
        "announcement_enabled": (
            get_setting_value(
                db=db,
                key=SETTING_KEYS[
                    "announcement_enabled"
                ],
                default="false",
            ).lower()
            == "true"
        ),
    }