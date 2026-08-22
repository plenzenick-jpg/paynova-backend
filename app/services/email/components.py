from html import escape


# ============================================================
# PAYNOVA COLORS
# ============================================================

GREEN = "#16A05D"
DARK = "#0B1712"
TEXT = "#17231D"
MUTED = "#6B7771"
BORDER = "#E4EBE7"

SUCCESS_BG = "#EFFAF4"
SUCCESS_BORDER = "#CDEBDD"
SUCCESS_TEXT = "#167344"

WARNING_BG = "#FFF8E8"
WARNING_BORDER = "#F0DCA8"
WARNING_TEXT = "#765D16"

DANGER_BG = "#FFF2F2"
DANGER_BORDER = "#F1D0D0"
DANGER_TEXT = "#8B3030"

INFO_BG = "#F1F6FF"
INFO_BORDER = "#D5E2F7"
INFO_TEXT = "#315A8C"


# ============================================================
# HELPERS
# ============================================================

def safe(value: object) -> str:
    """
    Escape dynamic values before inserting them into HTML.
    """
    return escape(str(value))


# ============================================================
# DETAIL TABLE
# ============================================================

def detail_table(
    rows: list[tuple[str, object]],
) -> str:
    """
    Create a reusable PayNova detail table.

    Example:
        detail_table([
            ("User ID", "#124"),
            ("Email", "user@example.com"),
            ("Reference", "PN-DEP-123"),
        ])
    """

    rendered_rows = ""

    for label, value in rows:
        rendered_rows += f"""
        <tr>

            <td style="
                padding:12px 0;
                border-bottom:1px solid {BORDER};
                color:{MUTED};
                font-size:13px;
                line-height:20px;
                width:42%;
                vertical-align:top;
            ">
                {safe(label)}
            </td>

            <td style="
                padding:12px 0;
                border-bottom:1px solid {BORDER};
                color:{TEXT};
                font-size:14px;
                line-height:20px;
                font-weight:700;
                text-align:right;
                vertical-align:top;
                word-break:break-word;
            ">
                {safe(value)}
            </td>

        </tr>
        """

    return f"""
    <div style="
        padding:18px 20px;
        background:#FAFCFB;
        border:1px solid {BORDER};
        border-radius:17px;
    ">

        <table
            role="presentation"
            width="100%"
            cellpadding="0"
            cellspacing="0"
            border="0"
            style="
                width:100%;
                border-collapse:collapse;
            "
        >

            {rendered_rows}

        </table>

    </div>
    """


# ============================================================
# AMOUNT CARD
# ============================================================

def amount_card(
    amount: object,
    label: str = "TRANSACTION AMOUNT",
) -> str:
    """
    Large financial amount display.
    """

    return f"""
    <div style="
        margin-bottom:22px;
        padding:23px 20px;
        background:{DARK};
        border-radius:18px;
        text-align:center;
    ">

        <div style="
            margin-bottom:7px;
            color:#9EACA5;
            font-size:10px;
            line-height:14px;
            font-weight:800;
            letter-spacing:1px;
        ">
            {safe(label)}
        </div>

        <div style="
            color:#FFFFFF;
            font-size:30px;
            line-height:38px;
            font-weight:800;
            letter-spacing:-0.8px;
        ">
            {safe(amount)}
        </div>

    </div>
    """


# ============================================================
# ACTION REQUIRED
# ============================================================

def action_required(
    message: str,
    *,
    tone: str = "warning",
) -> str:
    """
    Reusable action-required card.

    tone:
        warning
        danger
        info
        success
    """

    tones = {
        "warning": (
            WARNING_BG,
            WARNING_BORDER,
            WARNING_TEXT,
            "!",
        ),
        "danger": (
            DANGER_BG,
            DANGER_BORDER,
            DANGER_TEXT,
            "!",
        ),
        "info": (
            INFO_BG,
            INFO_BORDER,
            INFO_TEXT,
            "i",
        ),
        "success": (
            SUCCESS_BG,
            SUCCESS_BORDER,
            SUCCESS_TEXT,
            "✓",
        ),
    }

    background, border, text, icon = tones.get(
        tone,
        tones["warning"],
    )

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
            color:{text};
            font-size:12px;
            line-height:17px;
            font-weight:800;
            letter-spacing:0.5px;
        ">
            {icon} ACTION REQUIRED
        </div>

        <div style="
            color:{text};
            font-size:13px;
            line-height:20px;
        ">
            {safe(message)}
        </div>

    </div>
    """


# ============================================================
# INFORMATION CARD
# ============================================================

def info_card(
    title: str,
    message: str,
    *,
    tone: str = "info",
) -> str:
    """
    Reusable information/message card.
    """

    tones = {
        "info": (
            INFO_BG,
            INFO_BORDER,
            INFO_TEXT,
        ),
        "success": (
            SUCCESS_BG,
            SUCCESS_BORDER,
            SUCCESS_TEXT,
        ),
        "warning": (
            WARNING_BG,
            WARNING_BORDER,
            WARNING_TEXT,
        ),
        "danger": (
            DANGER_BG,
            DANGER_BORDER,
            DANGER_TEXT,
        ),
    }

    background, border, text = tones.get(
        tone,
        tones["info"],
    )

    return f"""
    <div style="
        margin-top:20px;
        padding:17px 18px;
        background:{background};
        border:1px solid {border};
        border-radius:15px;
    ">

        <div style="
            margin-bottom:5px;
            color:{text};
            font-size:13px;
            line-height:18px;
            font-weight:800;
        ">
            {safe(title)}
        </div>

        <div style="
            color:{text};
            font-size:13px;
            line-height:20px;
        ">
            {safe(message)}
        </div>

    </div>
    """


# ============================================================
# REFERENCE CARD
# ============================================================

def reference_card(
    reference: str,
    label: str = "REFERENCE",
) -> str:
    """
    Highlight an important transaction/reference ID.
    """

    return f"""
    <div style="
        margin-top:20px;
        padding:14px 16px;
        background:#F6F9F7;
        border:1px solid {BORDER};
        border-radius:13px;
    ">

        <div style="
            margin-bottom:5px;
            color:{MUTED};
            font-size:10px;
            line-height:14px;
            font-weight:800;
            letter-spacing:0.8px;
        ">
            {safe(label)}
        </div>

        <div style="
            color:{TEXT};
            font-size:13px;
            line-height:19px;
            font-weight:700;
            word-break:break-all;
        ">
            {safe(reference)}
        </div>

    </div>
    """


# ============================================================
# USER CARD
# ============================================================

def user_card(
    *,
    user_id: int | str,
    email: str,
    name: str | None = None,
) -> str:
    """
    Reusable user information section.
    """

    rows = [
        ("User ID", f"#{user_id}"),
    ]

    if name:
        rows.append(("Name", name))

    rows.append(("Email", email))

    return f"""
    <div style="
        margin-bottom:20px;
    ">

        <div style="
            margin-bottom:10px;
            color:{TEXT};
            font-size:13px;
            line-height:18px;
            font-weight:800;
        ">
            USER DETAILS
        </div>

        {detail_table(rows)}

    </div>
    """


# ============================================================
# SECTION TITLE
# ============================================================

def section_title(
    title: str,
) -> str:
    """
    Reusable small section heading.
    """

    return f"""
    <div style="
        margin:22px 0 10px;
        color:{TEXT};
        font-size:13px;
        line-height:18px;
        font-weight:800;
    ">
        {safe(title)}
    </div>
    """


# ============================================================
# DIVIDER
# ============================================================

def divider() -> str:
    """
    Reusable email divider.
    """

    return f"""
    <div style="
        height:1px;
        margin:24px 0;
        background:{BORDER};
        line-height:1px;
    "></div>
    """


# ============================================================
# STATUS COLORS
# ============================================================

def status_color(status: str) -> str:
    """
    Get the appropriate PayNova color for a status.
    """

    normalized = status.strip().lower()

    if normalized in {
        "approved",
        "completed",
        "success",
        "successful",
        "verified",
        "active",
    }:
        return GREEN

    if normalized in {
        "pending",
        "pending review",
        "processing",
        "under review",
    }:
        return "#D89B16"

    if normalized in {
        "rejected",
        "failed",
        "declined",
        "cancelled",
        "canceled",
        "blocked",
    }:
        return "#C53B3B"

    return "#4D7FC4"