"""merge system settings migration heads

Revision ID: 671c4b236fe3
Revises: 4135e451095a, add_paynova_system_settings
Create Date: 2026-08-22 02:00:56.541263

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '671c4b236fe3'
down_revision: Union[str, Sequence[str], None] = ('4135e451095a', 'add_paynova_system_settings')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
