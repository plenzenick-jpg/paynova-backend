from sqlalchemy.orm import Session

from app.models.notification_preferences import (
    NotificationPreferences,
)


def get_or_create_notification_preferences(
    db: Session,
    user_id: int,
) -> NotificationPreferences:

    preferences = (
        db.query(NotificationPreferences)
        .filter(
            NotificationPreferences.user_id == user_id
        )
        .first()
    )

    if preferences:
        return preferences

    preferences = NotificationPreferences(
        user_id=user_id,
        email_notifications=True,
        transaction_alerts=True,
        security_alerts=True,
        task_notifications=True,
    )

    db.add(preferences)
    db.commit()
    db.refresh(preferences)

    return preferences


def update_notification_preferences(
    db: Session,
    user_id: int,
    email_notifications: bool,
    transaction_alerts: bool,
    task_notifications: bool,
) -> NotificationPreferences:

    preferences = get_or_create_notification_preferences(
        db,
        user_id,
    )

    preferences.email_notifications = (
        email_notifications
    )

    preferences.transaction_alerts = (
        transaction_alerts
    )

    # Security alerts cannot be disabled.
    preferences.security_alerts = True

    preferences.task_notifications = (
        task_notifications
    )

    db.commit()
    db.refresh(preferences)

    return preferences