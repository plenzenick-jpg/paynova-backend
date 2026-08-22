from decimal import Decimal
from html import escape
import logging

import resend

from app.core.config import settings


logger = logging.getLogger(__name__)


# ============================================================
# RESEND CONFIGURATION
# ============================================================


def _configure_resend() -> bool:
    """
    Configure Resend using the API key from application settings.
    """

    if not settings.email_enabled:
        logger.debug("PayNova admin email sending is disabled.")
        return False

    if not settings.resend_api_key:
        logger.error("RESEND_API_KEY is not configured.")
        return False

    resend.api_key = settings.resend_api_key

    return True


# ============================================================
# HELPERS
# ============================================================


def _safe(value) -> str:
    """
    Safely escape values before inserting them into HTML.
    """

    if value is None:
        return "—"

    return escape(str(value))


def _format_amount(amount) -> str:
    """
    Format monetary values as Nigerian Naira.
    """

    try:
        return f"₦{Decimal(str(amount)):,.2f}"
    except Exception:
        return f"₦{_safe(amount)}"


def _detail_row(
    label: str,
    value: str,
) -> str:
    """
    Create a reusable detail row.
    """

    return f"""
    <tr>
        <td style="
            padding:13px 0;
            border-bottom:1px solid #edf2ef;
            color:#7a857f;
            font-size:13px;
            width:42%;
            vertical-align:top;
        ">
            {_safe(label)}
        </td>

        <td style="
            padding:13px 0;
            border-bottom:1px solid #edf2ef;
            color:#18221d;
            font-size:14px;
            font-weight:700;
            text-align:right;
            vertical-align:top;
            word-break:break-word;
        ">
            {_safe(value)}
        </td>
    </tr>
    """


def _details_card(rows: str) -> str:
    """
    Create a reusable information card.
    """

    return f"""
    <div style="
        padding:20px;
        background:#f7faf8;
        border:1px solid #e0e9e3;
        border-radius:18px;
    ">
        <table style="
            width:100%;
            border-collapse:collapse;
        ">
            {rows}
        </table>
    </div>
    """


def _notice(
    message: str,
    *,
    background: str = "#f5faf7",
    border: str = "#dcece2",
    text_color: str = "#315c43",
    icon: str = "ℹ️",
) -> str:
    """
    Create a reusable notification box.
    """

    return f"""
    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:{background};
        border:1px solid {border};
        border-radius:14px;
        color:{text_color};
        font-size:13px;
        line-height:1.6;
    ">
        {icon} {_safe(message)}
    </div>
    """


# ============================================================
# BASE ADMIN EMAIL SENDER
# ============================================================


def send_admin_email(
    subject: str,
    html: str,
) -> bool:
    """
    Send an administrative notification to the configured
    PayNova admin email.

    Email failure is isolated from the main application
    business logic.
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
        logger.error("EMAIL_FROM is not configured.")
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
# SHARED EMAIL TEMPLATE
# ============================================================


def _admin_email_template(
    *,
    title: str,
    message: str,
    content: str,
    emoji: str = "●",
    status_label: str | None = None,
    status_color: str = "#168A45",
) -> str:
    """
    Shared PayNova administrative email layout.
    """

    status_html = ""

    if status_label:
        status_html = f"""
        <div style="
            display:inline-block;
            margin:0 0 22px;
            padding:7px 13px;
            background:{status_color};
            color:#ffffff;
            border-radius:999px;
            font-size:11px;
            font-weight:800;
            letter-spacing:.6px;
        ">
            {_safe(status_label)}
        </div>
        """

    return f"""
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <title>{_safe(title)}</title>
</head>

<body style="
    margin:0;
    padding:0;
    background:#f2f6f4;
    font-family:
        -apple-system,
        BlinkMacSystemFont,
        'Segoe UI',
        Arial,
        Helvetica,
        sans-serif;
    color:#18221d;
">

    <div style="
        width:100%;
        padding:32px 14px;
        box-sizing:border-box;
    ">

        <div style="
            max-width:640px;
            margin:0 auto;
            background:#ffffff;
            border:1px solid #dfe9e3;
            border-radius:24px;
            overflow:hidden;
        ">

            <!-- BRAND HEADER -->

            <div style="
                padding:28px 30px;
                background:#0d2117;
            ">

                <div style="
                    font-size:24px;
                    line-height:1;
                    font-weight:850;
                    letter-spacing:-.7px;
                    color:#ffffff;
                ">
                    Pay<span style="color:#45c978;">Nova</span>
                </div>

                <div style="
                    margin-top:8px;
                    color:#a9c4b3;
                    font-size:12px;
                    line-height:1.5;
                ">
                    Administrative Notification Center
                </div>

            </div>

            <!-- GREEN ACCENT -->

            <div style="
                height:4px;
                background:#168A45;
            "></div>

            <!-- CONTENT -->

            <div style="
                padding:34px 30px 36px;
            ">

                {status_html}

                <div style="
                    width:48px;
                    height:48px;
                    line-height:48px;
                    text-align:center;
                    background:#edf8f1;
                    border-radius:15px;
                    font-size:22px;
                    margin-bottom:18px;
                ">
                    {emoji}
                </div>

                <h1 style="
                    margin:0 0 11px;
                    color:#132019;
                    font-size:25px;
                    line-height:1.3;
                    letter-spacing:-.4px;
                ">
                    {_safe(title)}
                </h1>

                <p style="
                    margin:0 0 27px;
                    color:#68756e;
                    font-size:14px;
                    line-height:1.7;
                ">
                    {_safe(message)}
                </p>

                {content}

            </div>

            <!-- FOOTER -->

            <div style="
                padding:22px 30px;
                background:#f7faf8;
                border-top:1px solid #e7eee9;
                text-align:center;
            ">

                <div style="
                    color:#168A45;
                    font-size:13px;
                    font-weight:800;
                ">
                    PayNova
                </div>

                <div style="
                    margin-top:6px;
                    color:#8a958e;
                    font-size:11px;
                    line-height:1.6;
                ">
                    Automated administrative notification.
                    <br>
                    This mailbox is not monitored for replies.
                </div>

            </div>

        </div>

        <div style="
            max-width:640px;
            margin:14px auto 0;
            text-align:center;
            color:#9aa59f;
            font-size:10px;
            line-height:1.5;
        ">
            PayNova Administrative System
        </div>

    </div>

</body>
</html>
"""


# ============================================================
# ADMIN — NEW USER
# ============================================================


def send_admin_new_user_alert(
    user_id: int,
    user_email: str,
    first_name: str,
    last_name: str,
) -> bool:

    full_name = (
        f"{first_name} {last_name}".strip()
        or "Unknown User"
    )

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("Full Name", full_name),
            _detail_row("Email", user_email),
            _detail_row("Event", "New Registration"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "A new PayNova user has successfully registered. "
            "You can review the account from the admin dashboard.",
            icon="👤",
        )
    )

    html = _admin_email_template(
        title="New User Registered",
        message="A new user account has just been created on PayNova.",
        content=content,
        emoji="👤",
        status_label="NEW REGISTRATION",
        status_color="#168A45",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — New User",
        html=html,
    )


# ============================================================
# ADMIN — NEW DEPOSIT
# ============================================================


def send_admin_deposit_alert(
    user_id: int,
    user_email: str,
    amount,
    deposit_reference: str,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", deposit_reference),
            _detail_row("Status", "Pending Review"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "This deposit requires administrative review.",
            background="#fff8e8",
            border="#f1dfaa",
            text_color="#765b13",
            icon="⚡",
        )
    )

    html = _admin_email_template(
        title="New Deposit Submitted",
        message="A user has submitted a new deposit request.",
        content=content,
        emoji="💰",
        status_label="PENDING REVIEW",
        status_color="#D89B16",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — New Deposit",
        html=html,
    )


# ============================================================
# ADMIN — DEPOSIT APPROVED
# ============================================================


def send_admin_deposit_approved_alert(
    user_id: int,
    user_email: str,
    amount,
    deposit_reference: str,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", deposit_reference),
            _detail_row("Status", "Approved"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "The deposit has been approved.",
            icon="✓",
        )
    )

    html = _admin_email_template(
        title="Deposit Approved",
        message="A pending deposit has been approved by an administrator.",
        content=content,
        emoji="✓",
        status_label="APPROVED",
        status_color="#168A45",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — Deposit Approved",
        html=html,
    )


# ============================================================
# ADMIN — DEPOSIT REJECTED
# ============================================================


def send_admin_deposit_rejected_alert(
    user_id: int,
    user_email: str,
    amount,
    deposit_reference: str,
    reason: str | None = None,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", deposit_reference),
            _detail_row("Status", "Rejected"),
        ]
    )

    content = _details_card(rows)

    if reason:
        content += _notice(
            f"Rejection reason: {reason}",
            background="#fff2f2",
            border="#f1d1d1",
            text_color="#8b3030",
            icon="✕",
        )

    html = _admin_email_template(
        title="Deposit Rejected",
        message="A pending deposit has been rejected.",
        content=content,
        emoji="✕",
        status_label="REJECTED",
        status_color="#C53B3B",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — Deposit Rejected",
        html=html,
    )


# ============================================================
# ADMIN — NEW WITHDRAWAL
# ============================================================


def send_admin_withdrawal_alert(
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", withdrawal_reference),
            _detail_row("Status", "Pending Review"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "This withdrawal requires administrative review.",
            background="#fff8e8",
            border="#f1dfaa",
            text_color="#765b13",
            icon="⚡",
        )
    )

    html = _admin_email_template(
        title="New Withdrawal Request",
        message="A user has submitted a withdrawal request.",
        content=content,
        emoji="💸",
        status_label="PENDING REVIEW",
        status_color="#D89B16",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — New Withdrawal",
        html=html,
    )


# ============================================================
# ADMIN — WITHDRAWAL APPROVED
# ============================================================


def send_admin_withdrawal_approved_alert(
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", withdrawal_reference),
            _detail_row("Status", "Approved"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "The withdrawal request has been approved.",
            icon="✓",
        )
    )

    html = _admin_email_template(
        title="Withdrawal Approved",
        message="A withdrawal request has been approved.",
        content=content,
        emoji="✓",
        status_label="APPROVED",
        status_color="#168A45",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — Withdrawal Approved",
        html=html,
    )


# ============================================================
# ADMIN — WITHDRAWAL REJECTED
# ============================================================


def send_admin_withdrawal_rejected_alert(
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
    reason: str | None = None,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", withdrawal_reference),
            _detail_row("Status", "Rejected"),
        ]
    )

    content = _details_card(rows)

    if reason:
        content += _notice(
            f"Rejection reason: {reason}",
            background="#fff2f2",
            border="#f1d1d1",
            text_color="#8b3030",
            icon="✕",
        )

    html = _admin_email_template(
        title="Withdrawal Rejected",
        message="A withdrawal request has been rejected.",
        content=content,
        emoji="✕",
        status_label="REJECTED",
        status_color="#C53B3B",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — Withdrawal Rejected",
        html=html,
    )


# ============================================================
# ADMIN — WITHDRAWAL PROCESSED
# ============================================================


def send_admin_withdrawal_processed_alert(
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Amount", _format_amount(amount)),
            _detail_row("Reference", withdrawal_reference),
            _detail_row("Status", "Processed"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "The withdrawal has been marked as processed.",
            icon="✓",
        )
    )

    html = _admin_email_template(
        title="Withdrawal Processed",
        message="A withdrawal request has completed processing.",
        content=content,
        emoji="💸",
        status_label="PROCESSED",
        status_color="#168A45",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — Withdrawal Processed",
        html=html,
    )


# ============================================================
# ADMIN — TASK SUBMISSION
# ============================================================


def send_admin_task_submission_alert(
    user_id: int,
    user_email: str,
    task_id: int,
    task_title: str,
) -> bool:

    rows = "".join(
        [
            _detail_row("User ID", f"#{user_id}"),
            _detail_row("User Email", user_email),
            _detail_row("Task ID", f"#{task_id}"),
            _detail_row("Task", task_title),
            _detail_row("Status", "Under Review"),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            "The submitted task requires verification from "
            "the administration dashboard.",
            background="#f0f6ff",
            border="#d5e3f6",
            text_color="#315a8c",
            icon="📝",
        )
    )

    html = _admin_email_template(
        title="Task Submission Received",
        message="A user has submitted a task for verification.",
        content=content,
        emoji="📝",
        status_label="UNDER REVIEW",
        status_color="#4D7FC4",
    )

    return send_admin_email(
        subject="PayNova Admin Alert — Task Submission",
        html=html,
    )


# ============================================================
# ADMIN — SECURITY ALERT
# ============================================================


def send_admin_security_alert(
    event: str,
    description: str,
    user_id: int | None = None,
    user_email: str | None = None,
) -> bool:

    rows = ""

    if user_id is not None:
        rows += _detail_row(
            "User ID",
            f"#{user_id}",
        )

    if user_email:
        rows += _detail_row(
            "User Email",
            user_email,
        )

    rows += _detail_row(
        "Event",
        event,
    )

    content = (
        _details_card(rows)
        + _notice(
            description,
            background="#fff2f2",
            border="#f1d1d1",
            text_color="#8b3030",
            icon="🚨",
        )
    )

    html = _admin_email_template(
        title="Security Alert",
        message=(
            "PayNova detected a security-related event "
            "requiring attention."
        ),
        content=content,
        emoji="🚨",
        status_label="SECURITY ALERT",
        status_color="#C53B3B",
    )

    return send_admin_email(
        subject=f"PayNova Security Alert — {_safe(event)}",
        html=html,
    )


# ============================================================
# ADMIN — SYSTEM ALERT
# ============================================================


def send_admin_system_alert(
    event: str,
    description: str,
    severity: str = "WARNING",
) -> bool:

    severity_upper = severity.upper()

    if severity_upper == "CRITICAL":
        emoji = "🚨"
        status_color = "#C53B3B"

    elif severity_upper == "ERROR":
        emoji = "✕"
        status_color = "#C53B3B"

    else:
        emoji = "⚠️"
        status_color = "#D89B16"

    rows = "".join(
        [
            _detail_row("Event", event),
            _detail_row("Severity", severity_upper),
        ]
    )

    content = (
        _details_card(rows)
        + _notice(
            description,
            background="#f7f9f8",
            border="#e0e7e3",
            text_color="#4f5c55",
            icon=emoji,
        )
    )

    html = _admin_email_template(
        title="System Alert",
        message=(
            "PayNova has generated an administrative "
            "system alert."
        ),
        content=content,
        emoji=emoji,
        status_label=severity_upper,
        status_color=status_color,
    )

    return send_admin_email(
        subject=f"PayNova System Alert — {_safe(event)}",
        html=html,
    )