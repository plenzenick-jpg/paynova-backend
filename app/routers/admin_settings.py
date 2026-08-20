from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.roles import require_role
from app.models.user import User

from app.schemas.system_settings import (
    MaintenanceUpdateRequest,
    DepositSettingsRequest,
    WithdrawalSettingsRequest,
    ContactSettingsRequest,
    SocialLinksRequest,
    GeneralSettingsRequest,
    MaintenanceResponse,
    DepositSettingsResponse,
    SettingResponse,
)

from app.services.system_settings_service import (
    get_all_settings,
    set_setting,
    get_maintenance_status,
    set_maintenance_mode,
    update_deposit_settings,
    get_deposit_settings,
    set_withdrawal_enabled,
    update_contact_settings,
    get_contact_settings,
    update_social_links,
    get_social_links,
    update_general_settings,
    get_general_settings,
)


router = APIRouter(
    prefix="/admin/settings",
    tags=["Admin Settings"],
)


# ============================================================
# ALL SETTINGS
# ============================================================

@router.get(
    "",
    response_model=list[SettingResponse],
)
def all_settings(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_all_settings(
        db=db,
    )


# ============================================================
# MAINTENANCE
# ============================================================

@router.get(
    "/maintenance",
    response_model=MaintenanceResponse,
)
def maintenance_status(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_maintenance_status(
        db=db,
    )


@router.put(
    "/maintenance",
)
def update_maintenance(
    data: MaintenanceUpdateRequest,
    current_user: User = Depends(
        require_role("OWNER")
    ),
    db: Session = Depends(get_db),
):
    return set_maintenance_mode(
        db=db,
        enabled=data.enabled,
        message=data.message,
    )


# ============================================================
# DEPOSIT
# ============================================================

@router.get(
    "/deposit",
    response_model=DepositSettingsResponse,
)
def deposit_settings(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_deposit_settings(
        db=db,
    )


@router.put(
    "/deposit",
    response_model=DepositSettingsResponse,
)
def update_deposit(
    data: DepositSettingsRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_deposit_settings(
        db=db,
        enabled=data.enabled,
        bank_name=data.bank_name,
        account_name=data.account_name,
        account_number=data.account_number,
        instructions=data.instructions,
    )


# ============================================================
# WITHDRAWAL
# ============================================================

@router.put(
    "/withdrawal",
)
def update_withdrawal(
    data: WithdrawalSettingsRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    setting = set_withdrawal_enabled(
        db=db,
        enabled=data.enabled,
    )

    return {
        "message": "Withdrawal settings updated.",
        "enabled": data.enabled,
        "setting": setting.key,
    }


# ============================================================
# CONTACT
# ============================================================

@router.get(
    "/contact",
)
def contact_settings(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_contact_settings(
        db=db,
    )


@router.put(
    "/contact",
)
def update_contact(
    data: ContactSettingsRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_contact_settings(
        db=db,
        support_email=data.support_email,
        support_phone=data.support_phone,
        support_whatsapp=data.support_whatsapp,
        support_telegram=data.support_telegram,
    )


# ============================================================
# SOCIAL LINKS
# ============================================================

@router.get(
    "/social",
)
def social_links(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_social_links(
        db=db,
    )


@router.put(
    "/social",
)
def update_social(
    data: SocialLinksRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_social_links(
        db=db,
        telegram_link=data.telegram_link,
        whatsapp_link=data.whatsapp_link,
        facebook_link=data.facebook_link,
        instagram_link=data.instagram_link,
        tiktok_link=data.tiktok_link,
        twitter_link=data.twitter_link,
        website_url=data.website_url,
    )


# ============================================================
# GENERAL
# ============================================================

@router.get(
    "/general",
)
def general_settings(
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return get_general_settings(
        db=db,
    )


@router.put(
    "/general",
)
def update_general(
    data: GeneralSettingsRequest,
    current_user: User = Depends(
        require_role("OWNER", "ADMIN")
    ),
    db: Session = Depends(get_db),
):
    return update_general_settings(
        db=db,
        platform_name=data.platform_name,
        announcement=data.announcement,
        announcement_enabled=data.announcement_enabled,
    )