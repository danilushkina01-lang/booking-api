"""add calendar_data_stale to bookings

Revision ID: 98588ad682e1
Revises: c691cbf757f1
Create Date: 2026-12-20 09:32:22.113501

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '98588ad682e1'
down_revision: Union[str, Sequence[str], None] = 'c691cbf757f1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
