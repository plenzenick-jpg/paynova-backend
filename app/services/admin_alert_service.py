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
    Configure Resend using the PayNova application settings.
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
    subject: str,
    html: str,
) -> bool:
    """
    Send an administrative notification to the configured
    PayNova admin/owner email.

    Emails are NEVER sent to the affected user.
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
            "Subject=%s Response=%s",
            subject,
            response,
        )

        return True

    except Exception:
        logger.exception(
            "Failed to send PayNova admin email. "
            "Subject=%s",
            subject,
        )

        return False


# ============================================================
# SHARED EMAIL TEMPLATE
# ============================================================


def _admin_email_template(
    *,
    title: str,
    emoji: str,
    message: str,
    content: str,
    status_label: str | None = None,
    status_color: str = "#168A45",
) -> str:
    """
    Build the shared PayNova administrative email template.
    """

    safe_title = escape(title)
    safe_message = escape(message)
    safe_status = (
        escape(status_label)
        if status_label
        else ""
    )

    status_html = ""

    if status_label:
        status_html = f"""
        <div style="
            display:inline-block;
            margin:0 0 24px;
            padding:8px 14px;
            background:{status_color};
            color:#ffffff;
            border-radius:999px;
            font-size:11px;
            font-weight:800;
            letter-spacing:0.8px;
        ">
            {safe_status}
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

    <meta
        name="color-scheme"
        content="light"
    >

    <title>{safe_title}</title>
</head>

<body style="
    margin:0;
    padding:0;
    background:#f2f6f4;
    font-family:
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

            <!-- ================================================= -->
            <!-- HEADER -->
            <!-- ================================================= -->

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
                                font-size:24px;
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
                                Admin Notification Center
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
                                font-size:17px;
                                font-weight:900;
                            ">
                                PN
                            </div>

                        </td>

                    </tr>
                </table>

            </div>


            <!-- ================================================= -->
            <!-- CONTENT -->
            <!-- ================================================= -->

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


            <!-- ================================================= -->
            <!-- FOOTER -->
            <!-- ================================================= -->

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
                    Automated administrative notification.
                    <br>
                    This message was generated by PayNova.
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
    Create a reusable detail row.
    """

    safe_label = escape(str(label))
    safe_value = escape(str(value))

    return f"""
    <tr>

        <td style="
            padding:13px 0;
            border-bottom:1px solid #edf2ef;
            color:#7a857f;
            font-size:13px;
            width:42%;
        ">
            {safe_label}
        </td>

        <td style="
            padding:13px 0;
            border-bottom:1px solid #edf2ef;
            color:#18221d;
            font-size:14px;
            font-weight:700;
            text-align:right;
        ">
            {safe_value}
        </td>

    </tr>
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
    """
    Alert the administrator when a new user registers.
    """

    full_name = (
        f"{first_name} {last_name}".strip()
        or "Unknown User"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#f5faf7;
        border:1px solid #dcece2;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("Full Name", full_name)}
            {_detail_row("Email", user_email)}
            {_detail_row("Event", "New Registration")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:15px 17px;
        background:#eef9f2;
        border:1px solid #d4eadc;
        border-radius:14px;
        color:#276a43;
        font-size:13px;
        line-height:1.6;
    ">
        A new PayNova account has been created.
    </div>
    """

    html = _admin_email_template(
        title="New User Registered",
        emoji="👤",
        message=(
            "A new user account has just been "
            "created on PayNova."
        ),
        content=content,
        status_label="NEW REGISTRATION",
        status_color="#168A45",
    )

    return send_admin_email(
        subject="👤 PayNova Admin — New User",
        html=html,
    )


# ============================================================
# ADMIN — NEW SIGN IN
# ============================================================


def send_admin_new_signin_alert(
    user_id: int,
    user_email: str,
    first_name: str,
    last_name: str,
    ip_address: str | None = None,
) -> bool:
    """
    Alert the administrator when a user successfully signs in.
    """

    full_name = (
        f"{first_name} {last_name}".strip()
        or "Unknown User"
    )

    ip_display = (
        ip_address
        if ip_address
        else "Unavailable"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#f5faf7;
        border:1px solid #dcece2;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("Full Name", full_name)}
            {_detail_row("Email", user_email)}
            {_detail_row("IP Address", ip_display)}
            {_detail_row("Event", "Successful Sign-In")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:15px 17px;
        background:#eef5ff;
        border:1px solid #d6e2f2;
        border-radius:14px;
        color:#315a8c;
        font-size:13px;
        line-height:1.6;
    ">
        A PayNova user has successfully signed in.
        Review the activity if it appears unusual.
    </div>
    """

    html = _admin_email_template(
        title="New User Sign-In",
        emoji="🔐",
        message=(
            "A user has successfully signed in "
            "to their PayNova account."
        ),
        content=content,
        status_label="SUCCESSFUL SIGN-IN",
        status_color="#3478C7",
    )

    return send_admin_email(
        subject="🔐 PayNova Admin — New Sign-In",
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
    """
    Alert the administrator about a new deposit request.
    """

    formatted_amount = (
        f"₦{Decimal(str(amount)):,.2f}"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#f5faf7;
        border:1px solid #dcece2;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("User Email", user_email)}
            {_detail_row("Amount", formatted_amount)}
            {_detail_row("Reference", deposit_reference)}
            {_detail_row("Status", "Pending Review")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:#fff8e6;
        border:1px solid #f0dfad;
        border-radius:14px;
        color:#765d14;
        font-size:13px;
        line-height:1.6;
    ">
        ⚡ Action required: review this deposit
        from the PayNova admin panel.
    </div>
    """

    html = _admin_email_template(
        title="New Deposit Submitted",
        emoji="💰",
        message=(
            "A user has submitted a new deposit "
            "request that requires review."
        ),
        content=content,
        status_label="PENDING REVIEW",
        status_color="#D89B16",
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
    """
    Alert the administrator about a new withdrawal request.
    """

    formatted_amount = (
        f"₦{Decimal(str(amount)):,.2f}"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#fffaf2;
        border:1px solid #eee0c7;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("User Email", user_email)}
            {_detail_row("Amount", formatted_amount)}
            {_detail_row("Reference", withdrawal_reference)}
            {_detail_row("Status", "Pending Review")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:#fff8e6;
        border:1px solid #f0dfad;
        border-radius:14px;
        color:#765d14;
        font-size:13px;
        line-height:1.6;
    ">
        ⚡ Action required: review this withdrawal
        request from the PayNova admin panel.
    </div>
    """

    html = _admin_email_template(
        title="New Withdrawal Request",
        emoji="💸",
        message=(
            "A user has submitted a withdrawal "
            "request that requires review."
        ),
        content=content,
        status_label="PENDING REVIEW",
        status_color="#D89B16",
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
    """
    Alert the administrator when a withdrawal is approved.
    """

    formatted_amount = (
        f"₦{Decimal(str(amount)):,.2f}"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#f3faf6;
        border:1px solid #d9ebdf;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("User Email", user_email)}
            {_detail_row("Amount", formatted_amount)}
            {_detail_row("Balance", balance_type)}
            {_detail_row("Reference", withdrawal_reference)}
            {_detail_row("Approved By", f"Admin #{approved_by}")}
            {_detail_row("Status", "Approved")}
        </table>

    </div>
    """

    html = _admin_email_template(
        title="Withdrawal Approved",
        emoji="✅",
        message=(
            "A pending withdrawal has been approved "
            "and the user's selected balance has been debited."
        ),
        content=content,
        status_label="APPROVED",
        status_color="#168A45",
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
    """
    Alert the administrator when a withdrawal is rejected.
    """

    formatted_amount = (
        f"₦{Decimal(str(amount)):,.2f}"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#fff7f7;
        border:1px solid #efdada;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("User Email", user_email)}
            {_detail_row("Amount", formatted_amount)}
            {_detail_row("Reference", withdrawal_reference)}
            {_detail_row("Rejected By", f"Admin #{rejected_by}")}
            {_detail_row("Status", "Rejected")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:#fff1f1;
        border:1px solid #f0d3d3;
        border-radius:14px;
        color:#8b3030;
        font-size:13px;
        line-height:1.6;
    ">
        <strong>Rejection reason</strong><br>
        {escape(str(reason))}
    </div>
    """

    html = _admin_email_template(
        title="Withdrawal Rejected",
        emoji="❌",
        message=(
            "A pending withdrawal has been rejected "
            "by an administrator."
        ),
        content=content,
        status_label="REJECTED",
        status_color="#C53B3B",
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
    """
    Alert the administrator when a withdrawal is completed.
    """

    formatted_amount = (
        f"₦{Decimal(str(amount)):,.2f}"
    )

    content = f"""
    <div style="
        padding:20px;
        background:#f3faf6;
        border:1px solid #d9ebdf;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("User Email", user_email)}
            {_detail_row("Amount", formatted_amount)}
            {_detail_row("Reference", withdrawal_reference)}
            {_detail_row("Completed By", f"Admin #{completed_by}")}
            {_detail_row("Status", "Completed")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:#eef9f2;
        border:1px solid #d5eadd;
        border-radius:14px;
        color:#276a43;
        font-size:13px;
        line-height:1.6;
    ">
        The withdrawal has been marked as completed
        in PayNova.
    </div>
    """

    html = _admin_email_template(
        title="Withdrawal Completed",
        emoji="🏦",
        message=(
            "An approved withdrawal has been "
            "successfully marked as completed."
        ),
        content=content,
        status_label="COMPLETED",
        status_color="#168A45",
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
) -> bool:
    """
    Alert the administrator about a task submission.
    """

    content = f"""
    <div style="
        padding:20px;
        background:#f5f8fc;
        border:1px solid #dce5f0;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("User ID", f"#{user_id}")}
            {_detail_row("User Email", user_email)}
            {_detail_row("Task ID", f"#{task_id}")}
            {_detail_row("Task", task_title)}
            {_detail_row("Status", "Under Review")}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:#eef5ff;
        border:1px solid #d4e2f7;
        border-radius:14px;
        color:#315a8c;
        font-size:13px;
        line-height:1.6;
    ">
        📝 Action required: review the task submission
        from the PayNova admin panel.
    </div>
    """

    html = _admin_email_template(
        title="Task Submission Received",
        emoji="📝",
        message=(
            "A user has submitted a task "
            "for verification."
        ),
        content=content,
        status_label="UNDER REVIEW",
        status_color="#4D7FC4",
    )

    return send_admin_email(
        subject="📝 PayNova Admin — Task Submission",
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
    """
    Alert the administrator about a security event.
    """

    details = ""

    if user_id is not None:
        details += _detail_row(
            "User ID",
            f"#{user_id}",
        )

    if user_email:
        details += _detail_row(
            "User Email",
            user_email,
        )

    details += _detail_row(
        "Event",
        event,
    )

    content = f"""
    <div style="
        padding:20px;
        background:#fff7f7;
        border:1px solid #efdada;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {details}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:16px 18px;
        background:#fff1f1;
        border:1px solid #f0d3d3;
        border-radius:14px;
        color:#8b3030;
        font-size:13px;
        line-height:1.6;
    ">
        🚨 Please investigate this event from
        the PayNova administration dashboard.
    </div>

    <p style="
        margin:20px 0 0;
        color:#66736c;
        font-size:13px;
        line-height:1.6;
    ">
        {escape(str(description))}
    </p>
    """

    html = _admin_email_template(
        title="Security Alert",
        emoji="🚨",
        message=(
            "PayNova detected a security event "
            "that may require attention."
        ),
        content=content,
        status_label="SECURITY ALERT",
        status_color="#C53B3B",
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
    """
    Alert the administrator about a system event.
    """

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

    content = f"""
    <div style="
        padding:20px;
        background:#f8faf9;
        border:1px solid #e1e9e4;
        border-radius:18px;
    ">

        <table
            width="100%"
            style="border-collapse:collapse;"
        >
            {_detail_row("Event", event)}
            {_detail_row("Severity", severity_upper)}
        </table>

    </div>

    <div style="
        margin-top:20px;
        padding:18px;
        background:#f8faf9;
        border-radius:14px;
        color:#4f5c55;
        font-size:14px;
        line-height:1.7;
    ">
        {escape(str(description))}
    </div>
    """

    html = _admin_email_template(
        title="System Alert",
        emoji=emoji,
        message=(
            "PayNova has generated an "
            "administrative system alert."
        ),
        content=content,
        status_label=severity_upper,
        status_color=status_color,
    )

    return send_admin_email(
        subject=(
            f"{emoji} PayNova System Alert — {event}"
        ),
        html=html,
    )