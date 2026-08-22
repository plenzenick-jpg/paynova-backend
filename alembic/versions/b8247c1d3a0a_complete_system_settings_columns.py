"""complete system settings columns

Revision ID: complete_system_settings
Revises: 671c4b236fe3
Create Date: 2026-08-23
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "complete_system_settings"
down_revision = "671c4b236fe3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("system_settings")
    }

    # ---------------------------------------------------------
    # MINIMUM DEPOSIT
    # ---------------------------------------------------------

    if "minimum_deposit" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "minimum_deposit",
                sa.Numeric(15, 2),
                nullable=False,
                server_default="100.00",
            ),
        )

    # ---------------------------------------------------------
    # INVESTMENTS
    # ---------------------------------------------------------

    if "investments_enabled" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "investments_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
        )

    # ---------------------------------------------------------
    # TASKS
    # ---------------------------------------------------------

    if "tasks_enabled" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "tasks_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
        )

    # ---------------------------------------------------------
    # REFERRALS
    # ---------------------------------------------------------

    if "referrals_enabled" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "referrals_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
        )

    # ---------------------------------------------------------
    # SIGNUP BONUS
    # ---------------------------------------------------------

    if "signup_bonus_enabled" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "signup_bonus_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
        )

    if "signup_bonus_amount" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "signup_bonus_amount",
                sa.Numeric(15, 2),
                nullable=False,
                server_default="500.00",
            ),
        )

    # ---------------------------------------------------------
    # AUDIT
    # ---------------------------------------------------------

    if "updated_by" not in existing_columns:
        op.add_column(
            "system_settings",
            sa.Column(
                "updated_by",
                sa.Integer(),
                nullable=True,
            ),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("system_settings")
    }

    columns_to_remove = [
        "updated_by",
        "signup_bonus_amount",
        "signup_bonus_enabled",
        "referrals_enabled",
        "tasks_enabled",
        "investments_enabled",
        "minimum_deposit",
    ]

    for column_name in columns_to_remove:
        if column_name in existing_columns:
            op.drop_column(
                "system_settings",
                column_name,
            )