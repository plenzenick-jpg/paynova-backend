import logging
from decimal import Decimal
from html import escape
from typing import Any

import resend

from app.core.config import settings


logger = logging.getLogger(__name__)


# ============================================================
# RESEND CONFIGURATION
# ============================================================


def _configure_resend() -> bool:
    """
    Configure Resend using the PayNova application settings.
    """

    if not settings.email_enabled:
        logger.warning(
            "PayNova email sending is disabled."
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
# HELPERS
# ============================================================


def _money(amount: Any) -> str:
    """
    Format a value as Nigerian Naira.
    """

    return f"₦{Decimal(str(amount)):,.2f}"


def _safe(value: Any) -> str:
    """
    Safely escape dynamic values before inserting them
    into HTML email templates.
    """

    return escape(str(value))


def _full_name(
    first_name: str | None,
    last_name: str | None,
) -> str:
    """
    Build a safe display name.
    """

    name = (
        f"{first_name or ''} {last_name or ''}"
        .strip()
    )

    return name or "PayNova User"


# ============================================================
# BASE EMAIL SENDER
# ============================================================


def _send_email(
    *,
    recipient: str,
    subject: str,
    html: str,
) -> bool:
    """
    Send an email through Resend.

    Email failures are logged and returned as False instead
    of breaking the main PayNova transaction.
    """

    if not _configure_resend():
        return False

    if not recipient:
        logger.warning(
            "Email recipient is missing."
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
                "to": [recipient],
                "subject": subject,
                "html": html,
            }
        )

        logger.info(
            "PayNova email sent successfully. "
            "Recipient=%s Subject=%s Response=%s",
            recipient,
            subject,
            response,
        )

        return True

    except Exception:
        logger.exception(
            "Failed to send PayNova email. "
            "Recipient=%s Subject=%s",
            recipient,
            subject,
        )

        return False


# ============================================================
# ADMIN EMAIL
# ============================================================


def send_admin_email(
    subject: str,
    html: str,
) -> bool:
    """
    Send an administrative notification to the configured
    PayNova admin email.
    """

    if not settings.admin_email:
        logger.warning(
            "ADMIN_EMAIL is not configured."
        )
        return False

    return _send_email(
        recipient=settings.admin_email,
        subject=subject,
        html=html,
    )


# ============================================================
# SHARED EMAIL TEMPLATE
# ============================================================


def _email_template(
    *,
    title: str,
    emoji: str,
    message: str,
    content: str,
    status_label: str | None = None,
    status_color: str = "#168A45",
    admin: bool = False,
) -> str:
    """
    Build the shared PayNova email layout.
    """

    safe_title = _safe(title)
    safe_message = _safe(message)

    status_html = ""

    if status_label:
        status_html = f"""
        <div style="
            display:inline-block;
            margin:0 0 22px;
            padding:8px 14px;
            background:{status_color};
            color:#ffffff;
            border-radius:999px;
            font-size:11px;
            font-weight:800;
            letter-spacing:0.7px;
        ">
            {_safe(status_label)}
        </div>
        """

    header_subtitle = (
        "Admin Notification Center"
        if admin
        else "Secure Payment & Wallet Platform"
    )

    footer_message = (
        "Automated administrative notification."
        if admin
        else "This is an automated PayNova notification."
    )

    return f"""
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <meta
        name="color-scheme"
        content="light"
    >

    <title>{safe_title}</title>
</head>

<body style="
    margin:0;
    padding:0;
    background:#f3f7f5;
    font-family:Arial,Helvetica,sans-serif;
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

            <!-- HEADER -->

            <div style="
                padding:28px 30px;
                background:#0d2117;
            ">

                <table
                    width="100%"
                    cellpadding="0"
                    cellspacing="0"
                    border="0"
                >

                    <tr>

                        <td>

                            <div style="
                                font-size:25px;
                                line-height:1;
                                font-weight:900;
                                letter-spacing:-0.8px;
                                color:#ffffff;
                            ">
                                Pay<span style="
                                    color:#35c878;
                                ">Nova</span>
                            </div>

                            <div style="
                                margin-top:7px;
                                color:#9bb3a5;
                                font-size:12px;
                                line-height:1.5;
                            ">
                                {header_subtitle}
                            </div>

                        </td>

                        <td
                            align="right"
                            valign="middle"
                        >

                            <div style="
                                width:38px;
                                height:38px;
                                line-height:38px;
                                text-align:center;
                                background:#168A45;
                                color:#ffffff;
                                border-radius:12px;
                                font-size:14px;
                                font-weight:900;
                            ">
                                PN
                            </div>

                        </td>

                    </tr>

                </table>

            </div>


            <!-- CONTENT -->

            <div style="
                padding:34px 30px;
            ">

                {status_html}

                <div style="
                    font-size:38px;
                    line-height:1;
                    margin-bottom:18px;
                ">
                    {emoji}
                </div>

                <h1 style="
                    margin:0 0 12px;
                    font-size:25px;
                    line-height:1.3;
                    letter-spacing:-0.4px;
                    color:#18221d;
                ">
                    {safe_title}
                </h1>

                <p style="
                    margin:0 0 28px;
                    color:#66736c;
                    font-size:14px;
                    line-height:1.7;
                ">
                    {safe_message}
                </p>

                {content}

            </div>


            <!-- FOOTER -->

            <div style="
                padding:22px 30px;
                background:#f7faf8;
                border-top:1px solid #e5ece8;
                text-align:center;
            ">

                <div style="
                    color:#168A45;
                    font-size:14px;
                    font-weight:800;
                ">
                    PayNova
                </div>

                <div style="
                    margin-top:6px;
                    color:#89958e;
                    font-size:11px;
                    line-height:1.6;
                ">
                    {footer_message}
                    <br>
                    Please do not reply directly to this email.
                </div>

            </div>

        </div>

    </div>

</body>
</html>
"""


# ============================================================
# DETAIL ROW
# ============================================================


def _detail_row(
    label: str,
    value: str,
) -> str:
    """
    Create a reusable email detail row.
    """

    return f"""
    <tr>

        <td style="
            padding:13px 0;
            border-bottom:1px solid #edf2ef;
            color:#7a857f;
            font-size:13px;
            width:42%;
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
        ">
            {_safe(value)}
        </td>

    </tr>
    """


def _details_box(
    rows: list[tuple[str, str]],
    background: str = "#f5faf7",
    border: str = "#dcece2",
) -> str:
    """
    Build a reusable details box.
    """

    details = "".join(
        _detail_row(label, value)
        for label, value in rows
    )

    return f"""
    <div style="
        padding:20px;
        background:{background};
        border:1px solid {border};
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {details}
        </table>

    </div>
    """


def _notice_box(
    message: str,
    *,
    background: str = "#eef9f2",
    border: str = "#d5eadd",
    color: str = "#276a43",
) -> str:
    """
    Build a reusable notification box.
    """

    return f"""
    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:{background};
        border:1px solid {border};
        border-radius:14px;
        color:{color};
        font-size:13px;
        line-height:1.6;
    ">
        {message}
    </div>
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

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            (
                "Full Name",
                _full_name(first_name, last_name),
            ),
            ("Email", user_email),
            ("Event", "New Registration"),
        ]
    )

    content += _notice_box(
        "👤 A new PayNova user has successfully registered. "
        "You can review the account from the admin dashboard."
    )

    html = _email_template(
        title="New User Registered",
        emoji="👤",
        message=(
            "A new user account has just been "
            "created on PayNova."
        ),
        content=content,
        status_label="NEW REGISTRATION",
        status_color="#168A45",
        admin=True,
    )

    return send_admin_email(
        subject="👤 PayNova Admin — New User",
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

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            ("User Email", user_email),
            ("Amount", _money(amount)),
            ("Reference", deposit_reference),
            ("Status", "Pending Review"),
        ]
    )

    content += _notice_box(
        "⚡ Action required: review this deposit "
        "from the PayNova admin panel.",
        background="#fff8e6",
        border="#f0dfad",
        color="#765d14",
    )

    html = _email_template(
        title="New Deposit Submitted",
        emoji="💰",
        message=(
            "A user has submitted a new deposit "
            "request that requires review."
        ),
        content=content,
        status_label="PENDING REVIEW",
        status_color="#D89B16",
        admin=True,
    )

    return send_admin_email(
        subject="💰 PayNova Admin — New Deposit",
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

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            ("User Email", user_email),
            ("Amount", _money(amount)),
            ("Reference", withdrawal_reference),
            ("Status", "Pending Review"),
        ],
        background="#fffaf2",
        border="#eee0c7",
    )

    content += _notice_box(
        "⚡ Action required: review this withdrawal "
        "request from the PayNova admin panel.",
        background="#fff8e6",
        border="#f0dfad",
        color="#765d14",
    )

    html = _email_template(
        title="New Withdrawal Request",
        emoji="💸",
        message=(
            "A user has submitted a withdrawal "
            "request that requires review."
        ),
        content=content,
        status_label="PENDING REVIEW",
        status_color="#D89B16",
        admin=True,
    )

    return send_admin_email(
        subject="💸 PayNova Admin — New Withdrawal",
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
    balance_type: str,
    approved_by: int,
) -> bool:

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            ("User Email", user_email),
            ("Amount", _money(amount)),
            ("Balance", balance_type),
            ("Reference", withdrawal_reference),
            ("Approved By", f"Admin #{approved_by}"),
            ("Status", "Approved"),
        ]
    )

    html = _email_template(
        title="Withdrawal Approved",
        emoji="✅",
        message=(
            "A pending withdrawal has been approved "
            "and the selected user balance has been debited."
        ),
        content=content,
        status_label="APPROVED",
        status_color="#168A45",
        admin=True,
    )

    return send_admin_email(
        subject="✅ PayNova Admin — Withdrawal Approved",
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
    reason: str,
    rejected_by: int,
) -> bool:

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            ("User Email", user_email),
            ("Amount", _money(amount)),
            ("Reference", withdrawal_reference),
            ("Rejected By", f"Admin #{rejected_by}"),
            ("Status", "Rejected"),
        ],
        background="#fff7f7",
        border="#efdada",
    )

    content += _notice_box(
        f"""
        <strong>Rejection reason</strong><br>
        {_safe(reason)}
        """,
        background="#fff1f1",
        border="#f0d3d3",
        color="#8b3030",
    )

    html = _email_template(
        title="Withdrawal Rejected",
        emoji="❌",
        message=(
            "A pending withdrawal has been rejected "
            "by an administrator."
        ),
        content=content,
        status_label="REJECTED",
        status_color="#C53B3B",
        admin=True,
    )

    return send_admin_email(
        subject="❌ PayNova Admin — Withdrawal Rejected",
        html=html,
    )


# ============================================================
# ADMIN — WITHDRAWAL COMPLETED
# ============================================================


def send_admin_withdrawal_completed_alert(
    user_id: int,
    user_email: str,
    amount,
    withdrawal_reference: str,
    completed_by: int,
) -> bool:

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            ("User Email", user_email),
            ("Amount", _money(amount)),
            ("Reference", withdrawal_reference),
            ("Completed By", f"Admin #{completed_by}"),
            ("Status", "Completed"),
        ]
    )

    content += _notice_box(
        "The withdrawal has been marked as completed "
        "in PayNova."
    )

    html = _email_template(
        title="Withdrawal Completed",
        emoji="🏦",
        message=(
            "An approved withdrawal has been "
            "successfully completed."
        ),
        content=content,
        status_label="COMPLETED",
        status_color="#168A45",
        admin=True,
    )

    return send_admin_email(
        subject="🏦 PayNova Admin — Withdrawal Completed",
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
    reward,
    submission_id: int,
    submitted_at,
    review_url: str,
) -> bool:

    content = _details_box(
        [
            ("User ID", f"#{user_id}"),
            ("User Email", user_email),
            ("Task ID", f"#{task_id}"),
            ("Task", task_title),
            ("Reward", _money(reward)),
            ("Submission ID", f"#{submission_id}"),
            ("Submitted", str(submitted_at)),
            ("Status", "Pending Verification"),
        ],
        background="#f3fbfc",
        border="#d4eef2",
    )

    content += _notice_box(
        """
        <strong>⚡ Verification required</strong>
        <br>
        Review the user's submitted proof and task
        requirements from the PayNova administration panel
        before approving or rejecting the submission.
        """,
        background="#ecfeff",
        border="#c8eef2",
        color="#176477",
    )

    content += f"""
    <div style="
        margin-top:24px;
        text-align:center;
    ">
        <a
            href="{_safe(review_url)}"
            style="
                display:inline-block;
                padding:14px 24px;
                background:#0891b2;
                color:#ffffff;
                text-decoration:none;
                border-radius:12px;
                font-size:14px;
                font-weight:800;
            "
        >
            Review Submission →
        </a>
    </div>
    """

    html = _email_template(
        title="New Task Submission",
        emoji="📋",
        message=(
            "A user has submitted a completed task "
            "that requires administrative verification."
        ),
        content=content,
        status_label="PENDING VERIFICATION",
        status_color="#0891B2",
        admin=True,
    )

    return send_admin_email(
        subject="📋 PayNova Admin — New Task Submission",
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

    rows: list[tuple[str, str]] = []

    if user_id is not None:
        rows.append(
            ("User ID", f"#{user_id}")
        )

    if user_email:
        rows.append(
            ("User Email", user_email)
        )

    rows.append(
        ("Event", event)
    )

    content = _details_box(
        rows,
        background="#fff7f7",
        border="#efdada",
    )

    content += _notice_box(
        f"""
        🚨 Please investigate this event from the
        PayNova administration dashboard.
        <br><br>
        {_safe(description)}
        """,
        background="#fff1f1",
        border="#f0d3d3",
        color="#8b3030",
    )

    html = _email_template(
        title="Security Alert",
        emoji="🚨",
        message=(
            "PayNova detected a security event "
            "that may require administrator attention."
        ),
        content=content,
        status_label="SECURITY ALERT",
        status_color="#C53B3B",
        admin=True,
    )

    return send_admin_email(
        subject=f"🚨 PayNova Admin — {event}",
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
        emoji = "❌"
        status_color = "#C53B3B"

    else:
        emoji = "⚠️"
        status_color = "#D89B16"

    content = _details_box(
        [
            ("Event", event),
            ("Severity", severity_upper),
        ]
    )

    content += _notice_box(
        _safe(description),
        background="#f8faf9",
        border="#e1e9e4",
        color="#4f5c55",
    )

    html = _email_template(
        title="System Alert",
        emoji=emoji,
        message=(
            "PayNova has generated an "
            "administrative system alert."
        ),
        content=content,
        status_label=severity_upper,
        status_color=status_color,
        admin=True,
    )

    return send_admin_email(
        subject=f"{emoji} PayNova System Alert — {event}",
        html=html,
    )


# ============================================================
# USER EMAIL HELPERS
# ============================================================


def _send_user_email(
    *,
    user_email: str,
    subject: str,
    title: str,
    emoji: str,
    message: str,
    content: str,
    status_label: str | None = None,
    status_color: str = "#168A45",
) -> bool:

    html = _email_template(
        title=title,
        emoji=emoji,
        message=message,
        content=content,
        status_label=status_label,
        status_color=status_color,
        admin=False,
    )

    return _send_email(
        recipient=user_email,
        subject=subject,
        html=html,
    )


# ============================================================
# USER — DEPOSIT SUBMITTED
# ============================================================


def send_user_deposit_submitted_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    deposit_reference: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Reference", deposit_reference),
            ("Status", "Pending Review"),
        ]
    )

    content += _notice_box(
        "Your deposit request has been received. "
        "Your wallet will be credited after the deposit "
        "has been reviewed and approved."
    )

    return _send_user_email(
        user_email=user_email,
        subject="💰 PayNova — Deposit Submitted",
        title="Deposit Submitted",
        emoji="💰",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "we've received your deposit request."
        ),
        content=content,
        status_label="PENDING REVIEW",
        status_color="#D89B16",
    )


# ============================================================
# USER — DEPOSIT APPROVED
# ============================================================


def send_user_deposit_approved_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    deposit_reference: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Reference", deposit_reference),
            ("Status", "Approved"),
        ]
    )

    content += _notice_box(
        "Your deposit has been approved and your "
        "PayNova wallet has been credited."
    )

    return _send_user_email(
        user_email=user_email,
        subject="✅ PayNova — Deposit Approved",
        title="Deposit Approved",
        emoji="✅",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your deposit has been successfully approved."
        ),
        content=content,
        status_label="APPROVED",
        status_color="#168A45",
    )


# ============================================================
# USER — DEPOSIT REJECTED
# ============================================================


def send_user_deposit_rejected_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    deposit_reference: str,
    reason: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Reference", deposit_reference),
            ("Status", "Rejected"),
        ],
        background="#fff7f7",
        border="#efdada",
    )

    content += _notice_box(
        f"""
        <strong>Reason</strong><br>
        {_safe(reason)}
        """,
        background="#fff1f1",
        border="#f0d3d3",
        color="#8b3030",
    )

    return _send_user_email(
        user_email=user_email,
        subject="❌ PayNova — Deposit Rejected",
        title="Deposit Rejected",
        emoji="❌",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your deposit request was not approved."
        ),
        content=content,
        status_label="REJECTED",
        status_color="#C53B3B",
    )


# ============================================================
# USER — WITHDRAWAL SUBMITTED
# ============================================================


def send_user_withdrawal_submitted_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    withdrawal_reference: str,
    balance_type: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Balance", balance_type),
            ("Reference", withdrawal_reference),
            ("Status", "Pending Review"),
        ]
    )

    content += _notice_box(
        "Your withdrawal request has been received "
        "and is currently awaiting administrative review."
    )

    return _send_user_email(
        user_email=user_email,
        subject="💸 PayNova — Withdrawal Submitted",
        title="Withdrawal Submitted",
        emoji="💸",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your withdrawal request has been received."
        ),
        content=content,
        status_label="PENDING REVIEW",
        status_color="#D89B16",
    )


# ============================================================
# USER — WITHDRAWAL APPROVED
# ============================================================


def send_user_withdrawal_approved_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    withdrawal_reference: str,
    balance_type: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Balance", balance_type),
            ("Reference", withdrawal_reference),
            ("Status", "Approved"),
        ]
    )

    content += _notice_box(
        "Your withdrawal has been approved and is "
        "now being processed."
    )

    return _send_user_email(
        user_email=user_email,
        subject="✅ PayNova — Withdrawal Approved",
        title="Withdrawal Approved",
        emoji="✅",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your withdrawal has been approved."
        ),
        content=content,
        status_label="APPROVED",
        status_color="#168A45",
    )


# ============================================================
# USER — WITHDRAWAL REJECTED
# ============================================================


def send_user_withdrawal_rejected_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    withdrawal_reference: str,
    reason: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Reference", withdrawal_reference),
            ("Status", "Rejected"),
        ],
        background="#fff7f7",
        border="#efdada",
    )

    content += _notice_box(
        f"""
        <strong>Reason</strong><br>
        {_safe(reason)}
        """,
        background="#fff1f1",
        border="#f0d3d3",
        color="#8b3030",
    )

    return _send_user_email(
        user_email=user_email,
        subject="❌ PayNova — Withdrawal Rejected",
        title="Withdrawal Rejected",
        emoji="❌",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your withdrawal request was rejected."
        ),
        content=content,
        status_label="REJECTED",
        status_color="#C53B3B",
    )


# ============================================================
# USER — WITHDRAWAL COMPLETED
# ============================================================


def send_user_withdrawal_completed_email(
    *,
    user_email: str,
    first_name: str,
    amount,
    withdrawal_reference: str,
) -> bool:

    content = _details_box(
        [
            ("Amount", _money(amount)),
            ("Reference", withdrawal_reference),
            ("Status", "Completed"),
        ]
    )

    content += _notice_box(
        "Your withdrawal has been marked as completed. "
        "If you have any issue receiving the funds, "
        "please contact PayNova support."
    )

    return _send_user_email(
        user_email=user_email,
        subject="🏦 PayNova — Withdrawal Completed",
        title="Withdrawal Completed",
        emoji="🏦",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your withdrawal has been completed."
        ),
        content=content,
        status_label="COMPLETED",
        status_color="#168A45",
    )


# ============================================================
# USER — LOGIN ALERT
# ============================================================


def send_user_login_alert(
    *,
    user_email: str,
    first_name: str,
    ip_address: str | None = None,
) -> bool:

    ip_display = ip_address or "Unavailable"

    content = _details_box(
        [
            ("Event", "Successful Sign-In"),
            ("IP Address", ip_display),
        ],
        background="#f5f8fc",
        border="#dce5f0",
    )

    content += _notice_box(
        "If you do not recognize this sign-in, "
        "secure your PayNova account immediately.",
        background="#fff8e6",
        border="#f0dfad",
        color="#765d14",
    )

    return _send_user_email(
        user_email=user_email,
        subject="🔐 PayNova — New Sign-In",
        title="New Sign-In Detected",
        emoji="🔐",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your PayNova account was successfully signed in."
        ),
        content=content,
        status_label="SECURITY NOTICE",
        status_color="#3478C7",
    )


# ============================================================
# USER — TASK SUBMISSION
# ============================================================


def send_user_task_submitted_email(
    *,
    user_email: str,
    first_name: str,
    task_id: int,
    task_title: str,
) -> bool:

    content = _details_box(
        [
            ("Task ID", f"#{task_id}"),
            ("Task", task_title),
            ("Status", "Under Review"),
        ],
        background="#f5f8fc",
        border="#dce5f0",
    )

    content += _notice_box(
        "Your task submission has been received. "
        "You will be notified once it has been reviewed.",
        background="#eef5ff",
        border="#d4e2f7",
        color="#315a8c",
    )

    return _send_user_email(
        user_email=user_email,
        subject="📝 PayNova — Task Submitted",
        title="Task Submitted",
        emoji="📝",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your task submission has been received."
        ),
        content=content,
        status_label="UNDER REVIEW",
        status_color="#4D7FC4",
    )


# ============================================================
# USER — TASK APPROVED
# ============================================================


def send_user_task_approved_email(
    *,
    user_email: str,
    first_name: str,
    task_id: int,
    task_title: str,
    reward,
) -> bool:

    content = _details_box(
        [
            ("Task ID", f"#{task_id}"),
            ("Task", task_title),
            ("Reward", _money(reward)),
            ("Status", "Approved"),
        ]
    )

    content += _notice_box(
        "🎉 Your task has been verified successfully "
        "and your reward has been credited."
    )

    return _send_user_email(
        user_email=user_email,
        subject="🎉 PayNova — Task Approved",
        title="Task Approved",
        emoji="🎉",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "great news! Your task was approved."
        ),
        content=content,
        status_label="APPROVED",
        status_color="#168A45",
    )


# ============================================================
# USER — TASK REJECTED
# ============================================================


def send_user_task_rejected_email(
    *,
    user_email: str,
    first_name: str,
    task_id: int,
    task_title: str,
    reason: str,
) -> bool:

    content = _details_box(
        [
            ("Task ID", f"#{task_id}"),
            ("Task", task_title),
            ("Status", "Rejected"),
        ],
        background="#fff7f7",
        border="#efdada",
    )

    content += _notice_box(
        f"""
        <strong>Reason</strong><br>
        {_safe(reason)}
        """,
        background="#fff1f1",
        border="#f0d3d3",
        color="#8b3030",
    )

    return _send_user_email(
        user_email=user_email,
        subject="❌ PayNova — Task Review Update",
        title="Task Not Approved",
        emoji="❌",
        message=(
            f"Hi {_full_name(first_name, '')}, "
            "your task submission was not approved."
        ),
        content=content,
        status_label="REJECTED",
        status_color="#C53B3B",
    )


# ============================================================
# USER — GENERIC TRANSACTION EMAIL
# ============================================================


def send_user_transaction_email(
    *,
    user_email: str,
    first_name: str,
    title: str,
    message: str,
    transaction_type: str,
    amount,
    reference: str,
    status: str,
    emoji: str = "💳",
) -> bool:

    content = _details_box(
        [
            ("Transaction", transaction_type),
            ("Amount", _money(amount)),
            ("Reference", reference),
            ("Status", status),
        ]
    )

    return _send_user_email(
        user_email=user_email,
        subject=f"{emoji} PayNova — {title}",
        title=title,
        emoji=emoji,
        message=(
            f"Hi {_full_name(first_name, '')}, "
            f"{message}"
        ),
        content=content,
        status_label=status.upper(),
        status_color=(
            "#168A45"
            if status.upper() in {
                "APPROVED",
                "COMPLETED",
                "SUCCESS",
            }
            else "#D89B16"
        ),
    )

def send_password_reset_email(
    *,
    to_email: str,
    reset_token: str,
) -> bool:
    """
    Send a password reset email to a PayNova user.
    """

    reset_url = (
        f"{settings.frontend_url}/reset-password"
        f"?token={reset_token}"
    )

    html = _email_template(
        title="Reset Your PayNova Password",
        emoji="🔐",
        message=(
            "We received a request to reset your PayNova password."
        ),
        content=f"""
        <p style="
            margin:0 0 20px;
            font-size:15px;
            line-height:1.7;
            color:#4b5a52;
        ">
            Click the button below to create a new password.
            This link will expire shortly for your security.
        </p>

        <div style="margin:28px 0;">
            <a
                href="{_safe(reset_url)}"
                style="
                    display:inline-block;
                    padding:14px 24px;
                    background:#6d4aff;
                    color:#ffffff;
                    text-decoration:none;
                    border-radius:10px;
                    font-size:14px;
                    font-weight:700;
                "
            >
                Reset Password
            </a>
        </div>

        <p style="
            margin:0;
            font-size:13px;
            line-height:1.6;
            color:#718078;
        ">
            If you did not request a password reset, you can safely
            ignore this email. Your password will remain unchanged.
        </p>
        """,
        status_label="PASSWORD RESET",
        status_color="#6d4aff",
    )

    return _send_email(
        recipient=to_email,
        subject="Reset your PayNova password",
        html=html,
    )