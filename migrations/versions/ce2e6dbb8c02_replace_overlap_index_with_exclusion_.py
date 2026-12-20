"""replace overlap index with exclusion constraint

Revision ID: ce2e6dbb8c02
Revises: 98588ad682e1
Create Date: 2026-12-20 22:24:52.450519

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ce2e6dbb8c02'
down_revision: Union[str, Sequence[str], None] = '98588ad682e1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
