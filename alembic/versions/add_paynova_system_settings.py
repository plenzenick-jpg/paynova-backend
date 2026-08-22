"""add PayNova system settings

Revision ID: add_paynova_system_settings
Revises: 51c8a10d7f73
Create Date: 2026-08-21
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "add_paynova_system_settings"
down_revision = "51c8a10d7f73"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    tables = inspector.get_table_names()

    # ---------------------------------------------------------
    # CREATE TABLE IF IT DOES NOT EXIST
    # ---------------------------------------------------------

    if "system_settings" not in tables:
        op.create_table(
            "system_settings",

            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
                nullable=False,
            ),

            # GENERAL APP
            sa.Column(
                "site_name",
                sa.String(length=150),
                nullable=False,
                server_default="PayNova",
            ),

            sa.Column(
                "support_email",
                sa.String(length=255),
                nullable=True,
            ),

            sa.Column(
                "support_phone",
                sa.String(length=50),
                nullable=True,
            ),

            # MAINTENANCE
            sa.Column(
                "maintenance",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),

            sa.Column(
                "maintenance_message",
                sa.Text(),
                nullable=True,
            ),

            # USER REGISTRATION
            sa.Column(
                "registration_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),

            sa.Column(
                "email_verification_required",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),

            # DEPOSIT ACCOUNT
            sa.Column(
                "deposit_account_active",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),

            sa.Column(
                "deposit_bank_name",
                sa.String(length=150),
                nullable=True,
            ),

            sa.Column(
                "deposit_account_name",
                sa.String(length=150),
                nullable=True,
            ),

            sa.Column(
                "deposit_account_number",
                sa.String(length=50),
                nullable=True,
            ),

            sa.Column(
                "deposits_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),

            # WITHDRAWALS
            sa.Column(
                "withdrawals_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),

            sa.Column(
                "minimum_withdrawal",
                sa.Numeric(15, 2),
                nullable=False,
                server_default="7500.00",
            ),

            # TIMESTAMPS
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
            ),

            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
            ),
        )

    else:
        # -----------------------------------------------------
        # EXISTING TABLE
        # Add only missing columns.
        # -----------------------------------------------------

        existing_columns = {
            column["name"]
            for column in inspector.get_columns(
                "system_settings"
            )
        }

        columns = {
            "site_name": sa.String(150),
            "support_email": sa.String(255),
            "support_phone": sa.String(50),

            "maintenance": sa.Boolean(),
            "maintenance_message": sa.Text(),

            "registration_enabled": sa.Boolean(),
            "email_verification_required": sa.Boolean(),

            "deposit_account_active": sa.Boolean(),
            "deposit_bank_name": sa.String(150),
            "deposit_account_name": sa.String(150),
            "deposit_account_number": sa.String(50),
            "deposits_enabled": sa.Boolean(),

            "withdrawals_enabled": sa.Boolean(),
            "minimum_withdrawal": sa.Numeric(15, 2),

            "created_at": sa.DateTime(),
            "updated_at": sa.DateTime(),
        }

        defaults = {
            "site_name": "PayNova",
            "maintenance": False,
            "registration_enabled": True,
            "email_verification_required": False,
            "deposit_account_active": False,
            "deposits_enabled": True,
            "withdrawals_enabled": True,
            "minimum_withdrawal": 7500.00,
        }

        for column_name, column_type in columns.items():
            if column_name in existing_columns:
                continue

            kwargs = {
                "nullable": True,
            }

            if column_name in defaults:
                kwargs["server_default"] = str(
                    defaults[column_name]
                )

                if isinstance(defaults[column_name], bool):
                    kwargs["server_default"] = (
                        sa.true()
                        if defaults[column_name]
                        else sa.false()
                    )

            op.add_column(
                "system_settings",
                sa.Column(
                    column_name,
                    column_type,
                    **kwargs,
                ),
            )

        # Make required fields non-null after existing rows
        # have received defaults.
        for column_name in (
            "site_name",
            "maintenance",
            "registration_enabled",
            "email_verification_required",
            "deposit_account_active",
            "deposits_enabled",
            "withdrawals_enabled",
            "minimum_withdrawal",
        ):
            if column_name not in existing_columns:
                op.alter_column(
                    "system_settings",
                    column_name,
                    nullable=False,
                )


def downgrade() -> None:
    # This migration intentionally does not drop individual
    # settings from an existing table because those columns
    # may already have been used by the application.
    pass