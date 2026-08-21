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

            if settings.smtp_use_tls:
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


# ============================================================
# INVESTMENT STARTED
# ============================================================

def send_investment_started_email(
    to_email: str,
    amount,
    investment_id: int,
    plan_name: str,
    daily_profit,
    cycle_days: int,
) -> bool:

    subject = "Your PayNova Investment Has Started"

    body = f"""
Hello,

Your PayNova investment has been successfully started.

Investment Details
------------------
Investment ID:
#{investment_id}

Plan:
{plan_name}

Investment Amount:
₦{Decimal(str(amount)):,.2f}

Daily Profit:
₦{Decimal(str(daily_profit)):,.2f}

Investment Cycle:
{cycle_days} days

Status:
ACTIVE

Your investment is now active and eligible for its
scheduled daily profit payouts.

You can view your investment and payout history from
your PayNova account.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# INVESTMENT PROFIT PAID
# ============================================================

def send_investment_profit_email(
    to_email: str,
    amount,
    investment_id: int,
    day_number: int,
    cycle_days: int,
) -> bool:

    subject = "Your PayNova Investment Profit Has Been Paid"

    body = f"""
Hello,

Your PayNova investment profit has been credited
successfully.

Investment Details
------------------
Investment ID:
#{investment_id}

Profit Paid:
₦{Decimal(str(amount)):,.2f}

Investment Day:
{day_number} of {cycle_days}

Status:
PAID

The profit has been credited to your PayNova wallet.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# INVESTMENT COMPLETED
# ============================================================

def send_investment_completed_email(
    to_email: str,
    investment_id: int,
    investment_amount,
    total_profit,
    cycle_days: int,
) -> bool:

    subject = "Your PayNova Investment Has Been Completed"

    body = f"""
Hello,

Your PayNova investment cycle has been completed.

Investment Details
------------------
Investment ID:
#{investment_id}

Investment Amount:
₦{Decimal(str(investment_amount)):,.2f}

Total Profit Earned:
₦{Decimal(str(total_profit)):,.2f}

Investment Cycle:
{cycle_days} days

Status:
COMPLETED

Your investment has reached the end of its scheduled
cycle.

Thank you for using PayNova.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )

# ============================================================
# ACCOUNT WELCOME
# ============================================================

def send_welcome_email(
    to_email: str,
    first_name: str,
) -> bool:
    subject = "Welcome to PayNova"

    body = f"""
Hello {first_name},

Welcome to PayNova.

Your account has been created successfully and you can
now start using the PayNova platform.

You can manage your wallet, deposits, withdrawals,
investments, tasks, referrals, and other PayNova services
from your dashboard.

Please keep your account credentials secure.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# PASSWORD CHANGED
# ============================================================

def send_password_changed_email(
    to_email: str,
) -> bool:
    subject = "Your PayNova Password Was Changed"

    body = """
Hello,

Your PayNova account password was changed successfully.

If you made this change, no further action is required.

If you did not change your password, please secure your
account immediately and contact PayNova support.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# LOGIN SECURITY ALERT
# ============================================================

def send_login_alert_email(
    to_email: str,
) -> bool:
    subject = "New PayNova Login"

    body = """
Hello,

A successful login to your PayNova account was detected.

If this was you, no action is required.

If you do not recognize this login, please secure your
account immediately by changing your password and
contacting PayNova support.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )

# ============================================================
# REFERRAL REWARD
# ============================================================

def send_referral_reward_email(
    to_email: str,
    amount,
    referred_user_id: int,
) -> bool:
    subject = "You Earned a PayNova Referral Reward"

    body = f"""
Hello,

Congratulations!

You have earned a PayNova referral reward.

Referral Details
----------------
Referred User:
#{referred_user_id}

Reward:
₦{Decimal(str(amount)):,.2f}

Status:
PAID

The referral reward has been credited to your PayNova
wallet.

Keep sharing your referral link to earn more rewards.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )

# ============================================================
# TASK ACCESS PURCHASE
# ============================================================

def send_task_access_email(
    to_email: str,
    amount,
    access_id: int,
) -> bool:
    subject = "PayNova Task Access Activated"

    body = f"""
Hello,

Your PayNova Task Access has been activated successfully.

Task Access Details
-------------------
Access ID:
#{access_id}

Amount Paid:
₦{Decimal(str(amount)):,.2f}

Status:
ACTIVE

You can now access eligible tasks from your PayNova
Task Wallet.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# TASK CLAIMED
# ============================================================

def send_task_claimed_email(
    to_email: str,
    task_id: int,
    task_title: str,
) -> bool:
    subject = "PayNova Task Claimed"

    body = f"""
Hello,

You have successfully claimed a PayNova task.

Task Details
-------------
Task:
{task_title}

Task ID:
#{task_id}

Status:
CLAIMED

Remember to complete the task according to the
instructions before submitting your proof.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# TASK SUBMITTED
# ============================================================

def send_task_submitted_email(
    to_email: str,
    task_id: int,
    task_title: str,
) -> bool:
    subject = "PayNova Task Submitted"

    body = f"""
Hello,

Your task submission has been received.

Task Details
-------------
Task:
{task_title}

Task ID:
#{task_id}

Status:
UNDER REVIEW

Your submission will be reviewed according to the task
verification requirements.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# TASK APPROVED
# ============================================================

def send_task_approved_email(
    to_email: str,
    task_id: int,
    task_title: str,
    reward,
) -> bool:
    subject = "Your PayNova Task Was Approved"

    body = f"""
Hello,

Great news!

Your PayNova task submission has been approved.

Task Details
-------------
Task:
{task_title}

Task ID:
#{task_id}

Reward:
₦{Decimal(str(reward)):,.2f}

Status:
APPROVED

Your task reward has been credited to your PayNova
account.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )


# ============================================================
# TASK REJECTED
# ============================================================

def send_task_rejected_email(
    to_email: str,
    task_id: int,
    task_title: str,
    reason: str,
) -> bool:
    subject = "Your PayNova Task Was Rejected"

    body = f"""
Hello,

Your PayNova task submission has been reviewed.

Task Details
-------------
Task:
{task_title}

Task ID:
#{task_id}

Status:
REJECTED

Reason:
{reason}

Please review the task requirements before attempting
another submission.

PayNova
"""

    return send_email(
        to_email=to_email,
        subject=subject,
        body=body,
    )