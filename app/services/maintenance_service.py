from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSetting


MAINTENANCE_KEY = "maintenance_mode"


def get_setting(
    db: Session,
    key: str,
):
    return db.scalar(
        select(SystemSetting).where(
            SystemSetting.key == key
        )
    )


def is_maintenance_mode(
    db: Session,
) -> bool:
    setting = get_setting(
        db=db,
        key=MAINTENANCE_KEY,
    )

    if not setting:
        return False

    return (
        setting.is_active
        and setting.value == "true"
    )


def set_maintenance_mode(
    db: Session,
    enabled: bool,
):
    setting = get_setting(
        db=db,
        key=MAINTENANCE_KEY,
    )

    if not setting:
        setting = SystemSetting(
            key=MAINTENANCE_KEY,
            value="true" if enabled else "false",
            is_active=True,
        )

        db.add(setting)

    else:
        setting.value = "true" if enabled else "false"
        setting.is_active = True

    db.commit()
    db.refresh(setting)

    return setting