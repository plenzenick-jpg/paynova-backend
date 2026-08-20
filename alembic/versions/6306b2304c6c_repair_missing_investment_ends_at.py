"""repair missing investment ends at

Revision ID: 6306b2304c6c
Revises: c2f0db3560c6
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "6306b2304c6c"
down_revision: Union[str, Sequence[str], None] = "c2f0db3560c6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add the missing column as nullable first so existing
    # investment rows do not cause a NOT NULL violation.
    op.add_column(
        "investments",
        sa.Column("ends_at", sa.DateTime(), nullable=True),
    )

    # Populate ends_at for existing investments.
    op.execute(
        """
        UPDATE investments
        SET ends_at = started_at + (cycle_days * INTERVAL '1 day')
        WHERE ends_at IS NULL
        """
    )

    # Make the column match the SQLAlchemy model.
    op.alter_column(
        "investments",
        "ends_at",
        existing_type=sa.DateTime(),
        nullable=False,
    )


def downgrade() -> None:
    op.drop_column("investments", "ends_at")