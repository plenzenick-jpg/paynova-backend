"""add withdrawal processing fields

Revision ID: 7a393490641a
Revises: f6a8ef51b804
Create Date: 2026-08-20 02:18:41.480183

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7a393490641a"
down_revision: Union[str, Sequence[str], None] = "f6a8ef51b804"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add withdrawal processing fields."""

    with op.batch_alter_table("withdrawals") as batch_op:
        batch_op.add_column(
            sa.Column(
                "processed_by",
                sa.Integer(),
                nullable=True,
            )
        )

        batch_op.add_column(
            sa.Column(
                "processed_at",
                sa.DateTime(),
                nullable=True,
            )
        )


def downgrade() -> None:
    """Remove withdrawal processing fields."""

    with op.batch_alter_table("withdrawals") as batch_op:
        batch_op.drop_column("processed_at")
        batch_op.drop_column("processed_by")