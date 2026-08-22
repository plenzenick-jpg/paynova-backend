from datetime import datetime
from pathlib import Path
from typing import Any

from jinja2 import (
    Environment,
    FileSystemLoader,
    select_autoescape,
)


# ============================================================
# TEMPLATE DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_DIR = BASE_DIR / "templates"


# ============================================================
# JINJA2 ENVIRONMENT
# ============================================================

jinja_env = Environment(
    loader=FileSystemLoader(
        str(TEMPLATE_DIR)
    ),
    autoescape=select_autoescape(
        enabled_extensions=(
            "html",
            "xml",
        ),
        default_for_string=True,
    ),
    trim_blocks=True,
    lstrip_blocks=True,
)


# ============================================================
# DEFAULT TEMPLATE CONTEXT
# ============================================================

def _default_context() -> dict[str, Any]:
    """
    Return values that are automatically available
    to every PayNova email template.
    """

    return {
        "current_year": datetime.utcnow().year,
        "support_email": None,
    }


# ============================================================
# RENDER EMAIL TEMPLATE
# ============================================================

def render_email_template(
    template_name: str,
    context: dict[str, Any] | None = None,
) -> str:
    """
    Render a PayNova HTML email template.

    Args:
        template_name:
            Template path relative to app/templates.

            Example:
                emails/admin/new_user.html

        context:
            Variables available to the template.

    Returns:
        Rendered HTML string.
    """

    template = jinja_env.get_template(
        template_name
    )

    template_context = _default_context()

    if context:
        template_context.update(
            context
        )

    return template.render(
        **template_context
    )


# ============================================================
# CHECK TEMPLATE
# ============================================================

def template_exists(
    template_name: str,
) -> bool:
    """
    Check whether a PayNova email template exists.
    """

    try:
        jinja_env.get_template(
            template_name
        )

        return True

    except Exception:
        return False