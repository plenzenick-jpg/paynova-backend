"""add investment ends at

Revision ID: 77662648049a
Revises: 7a393490641a
Create Date: 2026-08-20 03:46:16.555836

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "77662648049a"
down_revision: Union[str, Sequence[str], None] = "7a393490641a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Reconcile the existing database schema.

    The investments.ends_at column and withdrawals.processed_by
    column already exist in the database, so they must not be
    added again.

    SQLite requires table recreation to add the missing foreign
    key constraint.
    """

    with op.batch_alter_table(
        "withdrawals",
        schema=None,
        recreate="auto",
    ) as batch_op:

        batch_op.create_foreign_key(
            "fk_withdrawals_processed_by_users",
            "users",
            ["processed_by"],
            ["id"],
        )


def downgrade() -> None:
    """
    Remove the processed_by foreign key.

    The existing columns are intentionally retained because this
    migration is reconciling an already-existing schema.
    """

    with op.batch_alter_table(
        "withdrawals",
        schema=None,
        recreate="auto",
    ) as batch_op:

        batch_op.drop_constraint(
            "fk_withdrawals_processed_by_users",
            type_="foreignkey",
        )