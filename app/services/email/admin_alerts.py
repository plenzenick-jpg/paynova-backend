from decimal import Decimal

from app.core.config import settings

from app.services.email.layout import admin_email_template
from app.services.email.components import (
    action_required,
    amount_card,
    detail_table,
    info_card,
    reference_card,
    section_title,
    status_color,
    user_card,
)


# ============================================================
# HELPERS
# ============================================================

def _format_naira(amount) -> str:
    """
    Format a monetary amount as Nigerian Naira.
    """

    value = Decimal(str(amount))

    return f"₦{value:,.2f}"


# ============================================================
# ADMIN — NEW USER
# ============================================================

def build_new_user_email(
    *,
    user_id: int,
    user_email: str,
    first_name: str,
    last_name: str,
) -> tuple[str, str]:
    """
    Build the new-user administrative alert.

    Returns:
        subject, html
    """

    full_name = (
        f"{first_name} {last_name}".strip()
        or "Unknown User"
    )

    content = f"""
    {user_card(
        user_id=user_id,
        email=user_email,
        name=full_name,
    )}

    {section_title("REGISTRATION DETAILS")}

    {detail_table([
        ("Event", "New Registration"),
        ("Account Status", "Active"),
        ("Verification", "Pending"),
    ])}

    {info_card(
        "New account created",
        "A new user has successfully registered on PayNova. "
        "Review the account from the administration dashboard "
        "if further verification is required.",
        tone="success",
    )}
    """

    html = admin_email_template(
        title="New User Registered",
        category="USER ACTIVITY",
        message=(
            "A new user account has just been created "
            "on PayNova."
        ),
        status="NEW REGISTRATION",
        status_color=status_color("approved"),
        content=content,
    )

    subject = "PayNova Admin — New User Registered"

    return subject, html


# ============================================================
# ADMIN — NEW SIGN-IN
# ============================================================

def build_new_signin_email(
    *,
    user_id: int,
    user_email: str,
    first_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[str, str]:
    """
    Build a new-sign-in administrative alert.

    This is an admin/owner alert only.
    """

    full_name = (
        first_name.strip()
        if first_name
        else None
    )

    login_rows = [
        ("Event", "Successful Sign-in"),
    ]

    if ip_address:
        login_rows.append(
            ("IP Address", ip_address)
        )

    if user_agent:
        login_rows.append(
            ("Device", user_agent)
        )

    content = f"""
    {user_card(
        user_id=user_id,
        email=user_email,
        name=full_name,
    )}

    {section_title("SIGN-IN DETAILS")}

    {detail_table(login_rows)}

    {info_card(
        "Successful authentication",
        "The user successfully signed in to PayNova. "
        "If this activity appears unusual, review the "
        "account and security logs.",
        tone="info",
    )}
    """

    html = admin_email_template(
        title="New User Sign-in",
        category="SECURITY & ACCESS",
        message=(
            "A PayNova user has successfully signed in "
            "to their account."
        ),
        status="SIGN-IN",
        status_color=status_color("success"),
        content=content,
    )

    subject = "PayNova Admin — New User Sign-in"

    return subject, html


# ============================================================
# ADMIN — NEW DEPOSIT
# ============================================================

def build_new_deposit_email(
    *,
    user_id: int,
    user_email: str,
    amount,
    deposit_reference: str,
    first_name: str | None = None,
    last_name: str | None = None,
    payment_method: str | None = None,
) -> tuple[str, str]:
    """
    Build a new-deposit administrative alert.
    """

    full_name = None

    if first_name or last_name:
        full_name = (
            f"{first_name or ''} {last_name or ''}"
            .strip()
        )

    transaction_rows = [
        ("Amount", _format_naira(amount)),
        ("Reference", deposit_reference),
        ("Status", "Pending Review"),
    ]

    if payment_method:
        transaction_rows.insert(
            2,
            ("Payment Method", payment_method),
        )

    content = f"""
    {amount_card(
        _format_naira(amount),
        "DEPOSIT AMOUNT",
    )}

    {user_card(
        user_id=user_id,
        email=user_email,
        name=full_name,
    )}

    {section_title("DEPOSIT DETAILS")}

    {detail_table(transaction_rows)}

    {reference_card(
        deposit_reference,
        "DEPOSIT REFERENCE",
    )}

    {action_required(
        "A new deposit requires administrative review. "
        "Verify the payment and approve or reject the "
        "request from the PayNova administration dashboard.",
        tone="warning",
    )}
    """

    html = admin_email_template(
        title="New Deposit Request",
        category="FINANCIAL ACTIVITY",
        message=(
            "A user has submitted a new deposit request "
            "that requires your review."
        ),
        status="PENDING REVIEW",
        status_color=status_color("pending"),
        content=content,
    )

    subject = "PayNova Admin — New Deposit Request"

    return subject, html


# ============================================================
# ADMIN — NEW WITHDRAWAL
# ============================================================

def build_new_withdrawal_email(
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
) -> tuple[str, str]:
    """
    Build a new-withdrawal administrative alert.
    """

    full_name = None

    if first_name or last_name:
        full_name = (
            f"{first_name or ''} {last_name or ''}"
            .strip()
        )

    withdrawal_rows = [
        ("Amount", _format_naira(amount)),
        ("Reference", withdrawal_reference),
        ("Status", "Pending Review"),
    ]

    if bank_name:
        withdrawal_rows.insert(
            1,
            ("Bank", bank_name),
        )

    if account_name:
        withdrawal_rows.insert(
            2,
            ("Account Name", account_name),
        )

    if account_number:
        withdrawal_rows.insert(
            3,
            ("Account Number", account_number),
        )

    content = f"""
    {amount_card(
        _format_naira(amount),
        "WITHDRAWAL AMOUNT",
    )}

    {user_card(
        user_id=user_id,
        email=user_email,
        name=full_name,
    )}

    {section_title("WITHDRAWAL DETAILS")}

    {detail_table(withdrawal_rows)}

    {reference_card(
        withdrawal_reference,
        "WITHDRAWAL REFERENCE",
    )}

    {action_required(
        "A new withdrawal request requires administrative "
        "review. Verify the request and approve or reject "
        "it from the PayNova administration dashboard.",
        tone="warning",
    )}
    """

    html = admin_email_template(
        title="New Withdrawal Request",
        category="FINANCIAL ACTIVITY",
        message=(
            "A user has submitted a withdrawal request "
            "that requires your review."
        ),
        status="PENDING REVIEW",
        status_color=status_color("pending"),
        content=content,
    )

    subject = "PayNova Admin — New Withdrawal Request"

    return subject, html