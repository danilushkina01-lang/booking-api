"""add calendar_data_stale to bookings

Revision ID: c691cbf757f1
Revises: xxxx_add_resources_and_bookings
Create Date: 2026-12-20 09:25:25.468855

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c691cbf757f1'
down_revision: Union[str, Sequence[str], None] = 'xxxx_add_resources_and_bookings'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "bookings",
        sa.Column("calendar_data_stale", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("bookings", "calendar_data_stale")
