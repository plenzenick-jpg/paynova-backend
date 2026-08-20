from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.notification import Notification


# ============================================================
# CREATE NOTIFICATION
# ============================================================

def create_notification(
    db: Session,
    user_id: int,
    notification_type: str,
    title: str,
    message: str,
    reference_type: str | None = None,
    reference_id: int | None = None,
):
    notification = Notification(
        user_id=user_id,
        type=notification_type,
        title=title,
        message=message,
        reference_type=reference_type,
        reference_id=reference_id,
        is_read=False,
    )

    db.add(notification)

    db.flush()

    return notification


# ============================================================
# GET USER NOTIFICATIONS
# ============================================================

def get_user_notifications(
    db: Session,
    user_id: int,
    limit: int = 50,
    offset: int = 0,
):
    if limit < 1:
        limit = 1

    if limit > 100:
        limit = 100

    if offset < 0:
        offset = 0

    statement = (
        select(Notification)
        .where(
            Notification.user_id == user_id,
        )
        .order_by(
            Notification.created_at.desc(),
            Notification.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


# ============================================================
# GET UNREAD COUNT
# ============================================================

def get_unread_notification_count(
    db: Session,
    user_id: int,
) -> int:
    count = db.scalar(
        select(func.count(Notification.id))
        .where(
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        )
    )

    return count or 0


# ============================================================
# MARK ONE NOTIFICATION AS READ
# ============================================================

def mark_notification_as_read(
    db: Session,
    user_id: int,
    notification_id: int,
):
    notification = db.scalar(
        select(Notification)
        .where(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        )
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found.",
        )

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return notification


# ============================================================
# MARK ALL NOTIFICATIONS AS READ
# ============================================================

def mark_all_notifications_as_read(
    db: Session,
    user_id: int,
):
    notifications = db.scalars(
        select(Notification)
        .where(
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        )
    ).all()

    for notification in notifications:
        notification.is_read = True

    db.commit()

    return {
        "message": "All notifications marked as read.",
        "updated": len(notifications),
    }


# ============================================================
# DELETE ONE NOTIFICATION
# ============================================================

def delete_notification(
    db: Session,
    user_id: int,
    notification_id: int,
):
    notification = db.scalar(
        select(Notification)
        .where(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        )
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found.",
        )

    db.delete(notification)
    db.commit()

    return {
        "message": "Notification deleted.",
    }


# ============================================================
# DELETE ALL READ NOTIFICATIONS
# ============================================================

def delete_read_notifications(
    db: Session,
    user_id: int,
):
    notifications = db.scalars(
        select(Notification)
        .where(
            Notification.user_id == user_id,
            Notification.is_read.is_(True),
        )
    ).all()

    for notification in notifications:
        db.delete(notification)

    db.commit()

    return {
        "message": "Read notifications deleted.",
        "deleted": len(notifications),
    }