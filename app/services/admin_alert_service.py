import logging
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.services.email_service import send_email


logger = logging.getLogger(__name__)


# ============================================================
# GET OWNER EMAIL
# ============================================================

def get_owner_email(
    db: Session,
):
    owner = db.scalar(
        select(User)
        .where(
            User.role == "OWNER",
            User.is_active.is_(True),
        )
        .order_by(
            User.id.asc()
        )
    )

    if not owner:
        logger.warning(
            "No active OWNER account found for admin alert."
        )
        return None

    if not owner.email:
        logger.warning(
            "OWNER account does not have an email address."
        )
        return None

    return owner.email


# ============================================================
# SEND OWNER ALERT
# ============================================================

def send_owner_alert(
    db: Session,
    subject: str,
    body: str,
):
    """
    Send an administrative alert to the OWNER.

    Failure to send an alert must never break the
    main PayNova operation.
    """

    owner_email = get_owner_email(
        db=db,
    )

    if not owner_email:
        return False

    try:
        success = send_email(
            to_email=owner_email,
            subject=subject,
            body=body,
        )

        if not success:
            logger.error(
                "Failed to send OWNER alert: %s",
                subject,
            )

        return success

    except Exception:
        logger.exception(
            "Unexpected error while sending OWNER alert."
        )

        return False


# ============================================================
# NEW USER
# ============================================================

def send_admin_new_user_alert(
    db: Session,
    user: User,
):
    subject = "PayNova Admin Alert — New User Registered"

    body = f"""
Hello PayNova Owner,

A new user has registered on PayNova.

USER INFORMATION
----------------
User ID: {user.id}
Name: {user.first_name} {user.last_name}
Email: {user.email}
Role: {user.role}
Status: {"Active" if user.is_active else "Inactive"}

Please log in to the PayNova administration panel
to review the account if necessary.

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# NEW DEPOSIT REQUEST
# ============================================================

def send_admin_new_deposit_alert(
    db: Session,
    deposit,
):
    subject = "PayNova Admin Alert — New Deposit Request"

    body = f"""
Hello PayNova Owner,

A new deposit request has been created.

DEPOSIT INFORMATION
-------------------
Deposit ID: {deposit.id}
Reference: {deposit.reference}
User ID: {deposit.user_id}
Amount: ₦{Decimal(str(deposit.amount)):,.2f}
Status: {deposit.status}
Payment Method: {deposit.payment_method}

Created At:
{deposit.created_at}

The deposit is currently awaiting payment confirmation
and/or administrative approval.

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# DEPOSIT PAYMENT CONFIRMED
# ============================================================

def send_admin_deposit_confirmed_alert(
    db: Session,
    deposit,
):
    subject = (
        "PayNova Admin Alert — Deposit Payment Confirmed"
    )

    body = f"""
Hello PayNova Owner,

A user has confirmed payment for a deposit.

DEPOSIT INFORMATION
-------------------
Deposit ID: {deposit.id}
Reference: {deposit.reference}
User ID: {deposit.user_id}
Amount: ₦{Decimal(str(deposit.amount)):,.2f}

Payment Reference:
{deposit.payment_reference}

Status:
{deposit.status}

The deposit should now be reviewed by an administrator.

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# DEPOSIT APPROVED
# ============================================================

def send_admin_deposit_approved_alert(
    db: Session,
    deposit,
):
    subject = (
        "PayNova Admin Alert — Deposit Approved"
    )

    body = f"""
Hello PayNova Owner,

A deposit has been approved.

DEPOSIT INFORMATION
-------------------
Deposit ID: {deposit.id}
Reference: {deposit.reference}
User ID: {deposit.user_id}
Amount: ₦{Decimal(str(deposit.amount)):,.2f}

Status:
APPROVED

Transaction Reference:
{deposit.transaction_reference}

Approved At:
{deposit.approved_at}

The user's wallet has been credited.

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# DEPOSIT REJECTED
# ============================================================

def send_admin_deposit_rejected_alert(
    db: Session,
    deposit,
):
    subject = (
        "PayNova Admin Alert — Deposit Rejected"
    )

    body = f"""
Hello PayNova Owner,

A deposit has been rejected.

DEPOSIT INFORMATION
-------------------
Deposit ID: {deposit.id}
Reference: {deposit.reference}
User ID: {deposit.user_id}
Amount: ₦{Decimal(str(deposit.amount)):,.2f}

Status:
REJECTED

Reason:
{deposit.rejection_reason or "No reason provided"}

Rejected At:
{deposit.rejected_at}

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# NEW WITHDRAWAL REQUEST
# ============================================================

def send_admin_new_withdrawal_alert(
    db: Session,
    withdrawal,
):
    subject = (
        "PayNova Admin Alert — New Withdrawal Request"
    )

    body = f"""
Hello PayNova Owner,

A new withdrawal request has been submitted.

WITHDRAWAL INFORMATION
----------------------
Withdrawal ID: {withdrawal.id}
Reference: {withdrawal.reference}
User ID: {withdrawal.user_id}
Amount: ₦{Decimal(str(withdrawal.amount)):,.2f}
Balance Type: {withdrawal.balance_type}
Status: {withdrawal.status}

Created At:
{withdrawal.created_at}

The withdrawal is awaiting administrative review.

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# WITHDRAWAL APPROVED
# ============================================================

def send_admin_withdrawal_approved_alert(
    db: Session,
    withdrawal,
):
    subject = (
        "PayNova Admin Alert — Withdrawal Approved"
    )

    body = f"""
Hello PayNova Owner,

A withdrawal request has been approved.

WITHDRAWAL INFORMATION
----------------------
Withdrawal ID: {withdrawal.id}
Reference: {withdrawal.reference}
User ID: {withdrawal.user_id}
Amount: ₦{Decimal(str(withdrawal.amount)):,.2f}
Balance Type: {withdrawal.balance_type}

Status:
APPROVED

Reviewed By:
Admin ID {withdrawal.reviewed_by}

Reviewed At:
{withdrawal.reviewed_at}

The requested amount has been deducted from
the user's wallet.

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )


# ============================================================
# WITHDRAWAL REJECTED
# ============================================================

def send_admin_withdrawal_rejected_alert(
    db: Session,
    withdrawal,
):
    subject = (
        "PayNova Admin Alert — Withdrawal Rejected"
    )

    body = f"""
Hello PayNova Owner,

A withdrawal request has been rejected.

WITHDRAWAL INFORMATION
----------------------
Withdrawal ID: {withdrawal.id}
Reference: {withdrawal.reference}
User ID: {withdrawal.user_id}
Amount: ₦{Decimal(str(withdrawal.amount)):,.2f}
Balance Type: {withdrawal.balance_type}

Status:
REJECTED

Reason:
{withdrawal.rejection_reason or "No reason provided"}

Reviewed By:
Admin ID {withdrawal.reviewed_by}

Reviewed At:
{withdrawal.reviewed_at}

PayNova Admin System
"""

    return send_owner_alert(
        db=db,
        subject=subject,
        body=body,
    )