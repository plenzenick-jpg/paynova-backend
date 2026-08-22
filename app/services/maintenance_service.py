from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.system_setting import SystemSettings


def get_system_settings(
    db: Session,
) -> SystemSettings | None:
    return db.scalar(
        select(SystemSettings)
        .order_by(SystemSettings.id.asc())
    )


def is_maintenance_mode(
    db: Session,
) -> bool:
    settings = get_system_settings(db)

    if not settings:
        return False

    return settings.maintenance


def set_maintenance_mode(
    db: Session,
    enabled: bool,
) -> SystemSettings:
    settings = get_system_settings(db)

    if not settings:
        settings = SystemSettings(
            maintenance=enabled,
        )

        db.add(settings)

    else:
        settings.maintenance = enabled

    db.commit()
    db.refresh(settings)

    return settings