import logging

import resend

from app.core.config import settings

from app.services.email.admin_alerts import (
    build_new_deposit_email,
    build_new_signin_email,
    build_new_user_email,
    build_new_withdrawal_email,
)


logger = logging.getLogger(__name__)


# ============================================================
# RESEND CONFIGURATION
# ============================================================

def _configure_resend() -> bool:
    """
    Configure Resend using the PayNova settings.
    """

    if not settings.email_enabled:
        logger.warning(
            "PayNova admin email sending is disabled."
        )
        return False

    if not settings.resend_api_key:
        logger.error(
            "RESEND_API_KEY is not configured."
        )
        return False

    resend.api_key = settings.resend_api_key

    return True


# ============================================================
# BASE ADMIN EMAIL SENDER
# ============================================================

def send_admin_email(
    *,
    subject: str,
    html: str,
) -> bool:
    """
    Send an administrative email to the configured
    PayNova admin/owner email.

    Returns:
        True  -> email sent
        False -> email failed or is disabled
    """

    if not _configure_resend():
        return False

    if not settings.admin_email:
        logger.warning(
            "ADMIN_EMAIL is not configured. "
            "Admin email was not sent."
        )
        return False

    if not settings.email_from:
        logger.error(
            "EMAIL_FROM is not configured."
        )
        return False

    try:
        response = resend.Emails.send(
            {
                "from": settings.email_from,
                "to": [settings.admin_email],
                "subject": subject,
                "html": html,
            }
        )

        logger.info(
            "PayNova admin email sent successfully. "
            "subject=%s response=%s",
            subject,
            response,
        )

        return True

    except Exception:
        logger.exception(
            "Failed to send PayNova admin email. "
            "subject=%s",
            subject,
        )

        return False


# ============================================================
# NEW USER
# ============================================================

def send_admin_new_user_alert(
    *,
    user_id: int,
    user_email: str,
    first_name: str,
    last_name: str,
) -> bool:
    """
    Send a new-user registration alert.
    """

    subject, html = build_new_user_email(
        user_id=user_id,
        user_email=user_email,
        first_name=first_name,
        last_name=last_name,
    )

    return send_admin_email(
        subject=subject,
        html=html,
    )


# ============================================================
# NEW SIGN-IN
# ============================================================

def send_admin_new_signin_alert(
    *,
    user_id: int,
    user_email: str,
    first_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> bool:
    """
    Send a successful user sign-in alert.
    """

    subject, html = build_new_signin_email(
        user_id=user_id,
        user_email=user_email,
        first_name=first_name,
        ip_address=ip_address,
        user_agent=user_agent,
    )

    return send_admin_email(
        subject=subject,
        html=html,
    )


# ============================================================
# NEW DEPOSIT
# ============================================================

def send_admin_deposit_alert(
    *,
    user_id: int,
    user_email: str,
    amount,
    deposit_reference: str,
    first_name: str | None = None,
    last_name: str | None = None,
    payment_method: str | None = None,
) -> bool:
    """
    Send a new-deposit alert.
    """

    subject, html = build_new_deposit_email(
        user_id=user_id,
        user_email=user_email,
        amount=amount,
        deposit_reference=deposit_reference,
        first_name=first_name,
        last_name=last_name,
        payment_method=payment_method,
    )

    return send_admin_email(
        subject=subject,
        html=html,
    )


# ============================================================
# NEW WITHDRAWAL
# ============================================================

def send_admin_withdrawal_alert(
    *,
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
    first_name: str | None = None,
    last_name: str | None = None,
    bank_name: str | None = None,
    account_name: str | None = None,
    account_number: str | None = None,
) -> bool:
    """
    Send a new-withdrawal alert.
    """

    subject, html = build_new_withdrawal_email(
        user_id=user_id,
        user_email=user_email,
        amount=amount,
        withdrawal_reference=withdrawal_reference,
        first_name=first_name,
        last_name=last_name,
        bank_name=bank_name,
        account_name=account_name,
        account_number=account_number,
    )

    return send_admin_email(
        subject=subject,
        html=html,
    )