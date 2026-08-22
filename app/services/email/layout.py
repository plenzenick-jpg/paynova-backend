# app/services/email/layout.py

from html import escape


# ============================================================
# PAYNOVA BRAND
# ============================================================

PAYNOVA_GREEN = "#16A05D"
PAYNOVA_DARK = "#0B1712"
PAYNOVA_TEXT = "#17231D"
PAYNOVA_MUTED = "#6B7771"
PAYNOVA_BORDER = "#E4EBE7"
PAYNOVA_BACKGROUND = "#F3F7F5"
PAYNOVA_CARD = "#FFFFFF"


# ============================================================
# HELPERS
# ============================================================

def _safe(value: object) -> str:
    """
    Safely escape dynamic values before inserting them
    into HTML.
    """
    return escape(str(value))


def detail_row(
    label: str,
    value: object,
) -> str:
    """
    Reusable detail row.
    """

    return f"""
    <tr>
        <td style="
            padding:13px 0;
            border-bottom:1px solid {PAYNOVA_BORDER};
            color:{PAYNOVA_MUTED};
            font-size:13px;
            line-height:20px;
            width:42%;
            vertical-align:top;
        ">
            {_safe(label)}
        </td>

        <td style="
            padding:13px 0;
            border-bottom:1px solid {PAYNOVA_BORDER};
            color:{PAYNOVA_TEXT};
            font-size:14px;
            line-height:20px;
            font-weight:700;
            text-align:right;
            vertical-align:top;
        ">
            {_safe(value)}
        </td>
    </tr>
    """


def status_badge(
    label: str,
    background: str = PAYNOVA_GREEN,
) -> str:
    """
    Reusable status badge.
    """

    return f"""
    <span style="
        display:inline-block;
        padding:7px 11px;
        border-radius:999px;
        background:{background};
        color:#ffffff;
        font-size:11px;
        line-height:14px;
        font-weight:800;
        letter-spacing:0.5px;
        text-transform:uppercase;
    ">
        {_safe(label)}
    </span>
    """


def amount_card(
    amount: object,
    label: str = "TRANSACTION AMOUNT",
) -> str:
    """
    Large financial amount card.
    """

    return f"""
    <div style="
        margin:0 0 24px;
        padding:24px;
        background:{PAYNOVA_DARK};
        border-radius:18px;
        text-align:center;
    ">

        <div style="
            margin-bottom:8px;
            color:#9EACA5;
            font-size:10px;
            line-height:14px;
            font-weight:800;
            letter-spacing:1.1px;
        ">
            {_safe(label)}
        </div>

        <div style="
            color:#ffffff;
            font-size:30px;
            line-height:38px;
            font-weight:800;
            letter-spacing:-0.8px;
        ">
            {_safe(amount)}
        </div>

    </div>
    """


def action_required(
    message: str,
    background: str = "#FFF8E8",
    border: str = "#F0DCA8",
    text_color: str = "#765D16",
    icon: str = "!",
) -> str:
    """
    Reusable action-required notification.
    """

    return f"""
    <div style="
        margin-top:22px;
        padding:17px 18px;
        background:{background};
        border:1px solid {border};
        border-radius:15px;
    ">

        <div style="
            margin-bottom:6px;
            color:{text_color};
            font-size:13px;
            line-height:18px;
            font-weight:800;
        ">
            {icon} ACTION REQUIRED
        </div>

        <div style="
            color:{text_color};
            font-size:13px;
            line-height:20px;
        ">
            {_safe(message)}
        </div>

    </div>
    """


# ============================================================
# MASTER ADMIN EMAIL TEMPLATE
# ============================================================

def admin_email_template(
    *,
    title: str,
    message: str,
    content: str,
    category: str = "ADMIN NOTIFICATION",
    status: str | None = None,
    status_color: str = PAYNOVA_GREEN,
    footer_message: str = (
        "This is an automated administrative notification "
        "from PayNova."
    ),
) -> str:
    """
    Master PayNova administrative email layout.

    Every admin/owner email should use this template.
    """

    status_html = ""

    if status:
        status_html = f"""
        <div style="
            margin-bottom:20px;
        ">
            {status_badge(
                status,
                background=status_color,
            )}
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
        name="x-apple-disable-message-reformatting"
    >

    <title>{_safe(title)}</title>
</head>


<body style="
    margin:0;
    padding:0;
    width:100%;
    background:{PAYNOVA_BACKGROUND};
    font-family:
        Arial,
        Helvetica,
        sans-serif;
    color:{PAYNOVA_TEXT};
">

<table
    role="presentation"
    width="100%"
    cellpadding="0"
    cellspacing="0"
    border="0"
    style="
        width:100%;
        background:{PAYNOVA_BACKGROUND};
    "
>

<tr>
<td
    align="center"
    style="
        padding:36px 16px;
    "
>

<table
    role="presentation"
    width="620"
    cellpadding="0"
    cellspacing="0"
    border="0"
    style="
        width:100%;
        max-width:620px;
        background:{PAYNOVA_CARD};
        border:1px solid {PAYNOVA_BORDER};
        border-radius:22px;
        overflow:hidden;
    "
>


<!-- ====================================================== -->
<!-- HEADER -->
<!-- ====================================================== -->

<tr>
<td
    style="
        padding:25px 30px;
        background:{PAYNOVA_DARK};
    "
>

<table
    role="presentation"
    width="100%"
    cellpadding="0"
    cellspacing="0"
    border="0"
>

<tr>

<td
    valign="middle"
    style="
        color:#ffffff;
        font-size:20px;
        line-height:26px;
        font-weight:800;
        letter-spacing:-0.4px;
    "
>

<span style="
    display:inline-block;
    margin-right:8px;
    color:{PAYNOVA_GREEN};
    font-weight:900;
">
    PN
</span>

PayNova

</td>


<td
    align="right"
    valign="middle"
    style="
        color:#9EACA5;
        font-size:10px;
        line-height:14px;
        font-weight:800;
        letter-spacing:0.8px;
    "
>

ADMIN

</td>

</tr>

</table>

</td>
</tr>


<!-- ====================================================== -->
<!-- CONTENT -->
<!-- ====================================================== -->

<tr>
<td
    style="
        padding:34px 30px 30px;
    "
>

<!-- CATEGORY -->

<div style="
    margin-bottom:10px;
    color:{PAYNOVA_GREEN};
    font-size:11px;
    line-height:15px;
    font-weight:800;
    letter-spacing:1px;
">
    {_safe(category)}
</div>


<!-- TITLE -->

<h1 style="
    margin:0;
    color:{PAYNOVA_TEXT};
    font-size:27px;
    line-height:35px;
    font-weight:800;
    letter-spacing:-0.7px;
">
    {_safe(title)}
</h1>


<!-- MESSAGE -->

<p style="
    margin:12px 0 24px;
    color:{PAYNOVA_MUTED};
    font-size:14px;
    line-height:22px;
">
    {_safe(message)}
</p>


<!-- STATUS -->

{status_html}


<!-- CUSTOM CONTENT -->

{content}


</td>
</tr>


<!-- ====================================================== -->
<!-- FOOTER -->
<!-- ====================================================== -->

<tr>
<td
    style="
        padding:22px 30px;
        background:#F8FAF9;
        border-top:1px solid {PAYNOVA_BORDER};
    "
>

<div style="
    color:{PAYNOVA_GREEN};
    font-size:13px;
    line-height:18px;
    font-weight:800;
">
    PayNova
</div>


<div style="
    margin-top:5px;
    color:#8A958F;
    font-size:11px;
    line-height:17px;
">
    {_safe(footer_message)}
</div>


<div style="
    margin-top:10px;
    color:#A0AAA5;
    font-size:10px;
    line-height:15px;
">
    Please do not reply directly to this email.
</div>

</td>
</tr>


</table>

</td>
</tr>

</table>

</body>
</html>
"""