"""add task claim proof fields

Revision ID: c2f0db3560c6
Revises: 77662648049a
Create Date: 2026-08-20 22:53:38.774099

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c2f0db3560c6"
down_revision: Union[str, Sequence[str], None] = "77662648049a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Apply task verification, community, and account-linking fields."""

    # ============================================================
    # TASK CLAIM PROOF FIELDS
    # ============================================================

    op.add_column(
        "task_claims",
        sa.Column(
            "proof_file_url",
            sa.String(length=1000),
            nullable=True,
        ),
    )

    op.add_column(
        "task_claims",
        sa.Column(
            "proof_type",
            sa.String(length=30),
            nullable=True,
        ),
    )

    op.add_column(
        "task_claims",
        sa.Column(
            "proof_note",
            sa.Text(),
            nullable=True,
        ),
    )

    op.create_index(
        "ix_task_claims_reviewed_by",
        "task_claims",
        ["reviewed_by"],
        unique=False,
    )

    # ============================================================
    # TASK VERIFICATION FIELDS
    # ============================================================

    op.add_column(
        "tasks",
        sa.Column(
            "verification_target",
            sa.String(length=500),
            nullable=True,
        ),
    )

    op.add_column(
        "tasks",
        sa.Column(
            "allow_repeat",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )

    op.create_index(
        "ix_tasks_is_active",
        "tasks",
        ["is_active"],
        unique=False,
    )

    # ============================================================
    # USER ACCOUNT / COMMUNITY FIELDS
    # ============================================================

    op.add_column(
        "users",
        sa.Column(
            "community_prompt_seen",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )

    op.add_column(
        "users",
        sa.Column(
            "telegram_linked",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )

    op.add_column(
        "users",
        sa.Column(
            "whatsapp_linked",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )


def downgrade() -> None:
    """Reverse task verification, community, and account-linking fields."""

    # ============================================================
    # USER ACCOUNT / COMMUNITY FIELDS
    # ============================================================

    op.drop_column(
        "users",
        "whatsapp_linked",
    )

    op.drop_column(
        "users",
        "telegram_linked",
    )

    op.drop_column(
        "users",
        "community_prompt_seen",
    )

    # ============================================================
    # TASK VERIFICATION FIELDS
    # ============================================================

    op.drop_index(
        "ix_tasks_is_active",
        table_name="tasks",
    )

    op.drop_column(
        "tasks",
        "allow_repeat",
    )

    op.drop_column(
        "tasks",
        "verification_target",
    )

    # ============================================================
    # TASK CLAIM PROOF FIELDS
    # ============================================================

    op.drop_index(
        "ix_task_claims_reviewed_by",
        table_name="task_claims",
    )

    op.drop_column(
        "task_claims",
        "proof_note",
    )

    op.drop_column(
        "task_claims",
        "proof_type",
    )

    op.drop_column(
        "task_claims",
        "proof_file_url",
    )