import logging
import smtplib
from email.message import EmailMessage
from decimal import Decimal
from app.core.config import settings


logger = logging.getLogger(__name__)


def send_email(
    to_email: str,
    subject: str,
    body: str,
) -> bool:

    if not settings.email_enabled:
        logger.warning(
            "Email sending is disabled."
        )
        return False

    if not settings.smtp_host:
        logger.error(
            "SMTP_HOST is not configured."
        )
        return False

    if not settings.smtp_username:
        logger.error(
            "SMTP_USERNAME is not configured."
        )
        return False

    if not settings.smtp_password:
        logger.error(
            "SMTP_PASSWORD is not configured."
        )
        return False

    if not settings.smtp_from_email:
        logger.error(
            "SMTP_FROM_EMAIL is not configured."
        )
        return False

    message = EmailMessage()

    message["From"] = (
        f"{settings.smtp_from_name} "
        f"<{settings.smtp_from_email}>"
    )

    message["To"] = to_email
    message["Subject"] = subject

    message.set_content(body)

    try:
        with smtplib.SMTP(
            settings.smtp_host,
            settings.smtp_port,
            timeout=20,
        ) as server:

            server.starttls()

            server.login(
                settings.smtp_username,
                settings.smtp_password,
            )

            server.send_message(message)

        logger.info(
            "Email sent successfully to %s",
            to_email,
        )

        return True

    except Exception:
        logger.exception(
            "Failed to send email to %s",
            to_email,
        )

        return False

def send_password_reset_email(
    to_email: str,
    reset_token: str,
) -> bool:

    reset_url = (
        f"{settings.frontend_url}"
        f"/reset-password?token={reset_token}"
    )

    subject = "Reset Your PayNova Password"

    body = f"""
Hello,

We received a request to reset your PayNova password.

Click the link below to create a new password:

{reset_url}

This link expires in 15 minutes.

If you did not request a password reset, you can safely
ignore this email.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )

# ============================================================
# TRANSACTION EMAILS
# ============================================================

def send_transaction_email(
    to_email: str,
    transaction_type: str,
    amount,
    transaction_reference: str,
    description: str | None = None,
    balance_after=None,
) -> bool:
    """
    Send an email whenever a wallet transaction occurs.
    """

    subject = "PayNova Transaction Notification"

    body = f"""
Hello,

A transaction has been recorded on your PayNova account.

Transaction Type:
{transaction_type}

Amount:
₦{amount}

Transaction Reference:
{transaction_reference}
"""

    if description:
        body += f"""
Description:
{description}
"""

    if balance_after is not None:
        body += f"""
Available Balance After Transaction:
₦{balance_after}
"""

    body += """

If you did not authorize this transaction, please secure
your account and contact PayNova support.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# DEPOSIT CREATED
# ============================================================

def send_deposit_created_email(
    to_email: str,
    amount,
    deposit_reference: str,
) -> bool:

    subject = "PayNova Deposit Submitted"

    body = f"""
Hello,

Your PayNova deposit request has been submitted successfully.

Amount:
₦{amount}

Deposit Reference:
{deposit_reference}

Status:
PENDING

Your deposit will be reviewed and your wallet will be
credited once the deposit has been approved.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# DEPOSIT APPROVED
# ============================================================

def send_deposit_approved_email(
    to_email: str,
    amount,
    deposit_reference: str,
    balance_after=None,
) -> bool:

    subject = "PayNova Deposit Approved"

    body = f"""
Hello,

Your PayNova deposit has been approved.

Amount:
₦{amount}

Deposit Reference:
{deposit_reference}

Status:
APPROVED
"""

    if balance_after is not None:
        body += f"""
Your new available balance is:

₦{balance_after}
"""

    body += """

The deposited amount is now available in your PayNova
account.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# DEPOSIT REJECTED
# ============================================================

def send_deposit_rejected_email(
    to_email: str,
    amount,
    deposit_reference: str,
    reason: str,
) -> bool:

    subject = "PayNova Deposit Rejected"

    body = f"""
Hello,

Unfortunately, your PayNova deposit request has been
rejected.

Amount:
₦{amount}

Deposit Reference:
{deposit_reference}

Status:
REJECTED

Reason:
{reason}

If you believe this was a mistake, please contact
PayNova support.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# WITHDRAWAL REQUESTED
# ============================================================

def send_withdrawal_requested_email(
    to_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    subject = "PayNova Withdrawal Request Submitted"

    body = f"""
Hello,

Your PayNova withdrawal request has been submitted.

Amount:
₦{amount}

Withdrawal Reference:
{withdrawal_reference}

Status:
PENDING

Your withdrawal request is now awaiting processing.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# WITHDRAWAL APPROVED
# ============================================================

def send_withdrawal_approved_email(
    to_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    subject = "PayNova Withdrawal Approved"

    body = f"""
Hello,

Your PayNova withdrawal request has been approved.

Amount:
₦{amount}

Withdrawal Reference:
{withdrawal_reference}

Status:
APPROVED

Your withdrawal is now being processed.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# WITHDRAWAL REJECTED
# ============================================================

def send_withdrawal_rejected_email(
    to_email: str,
    amount,
    withdrawal_reference: str,
    reason: str,
) -> bool:

    subject = "PayNova Withdrawal Rejected"

    body = f"""
Hello,

Your PayNova withdrawal request has been rejected.

Amount:
₦{amount}

Withdrawal Reference:
{withdrawal_reference}

Status:
REJECTED

Reason:
{reason}

If you believe this was a mistake, please contact
PayNova support.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# WITHDRAWAL PROCESSED
# ============================================================

def send_withdrawal_processed_email(
    to_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    subject = "PayNova Withdrawal Processed"

    body = f"""
Hello,

Your PayNova withdrawal has been processed successfully.

Amount:
₦{amount}

Withdrawal Reference:
{withdrawal_reference}

Status:
COMPLETED

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )

def send_withdrawal_completed_email(
    to_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    subject = "Your PayNova Withdrawal Has Been Completed"

    body = f"""
Hello,

Your PayNova withdrawal has been completed successfully.

Withdrawal Details
------------------
Reference: {withdrawal_reference}
Amount: ₦{Decimal(str(amount)):,.2f}

The withdrawal has been processed and the funds have
been sent to your registered withdrawal account.

If you did not request this withdrawal, please contact
PayNova support immediately.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )