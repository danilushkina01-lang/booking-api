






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
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist;")
    # Обычный GIST-индекс только ускоряет поиск, но не запрещает пересечения.
    op.drop_index("bookings_no_overlap", table_name="bookings")
    op.execute("""
        ALTER TABLE bookings
        ADD CONSTRAINT bookings_no_overlap
        EXCLUDE USING gist (
            resource_id WITH =,
            tstzrange(starts_at, ends_at, '[)') WITH &&
        )
        WHERE (status IN ('pending', 'confirmed'));
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE bookings DROP CONSTRAINT bookings_no_overlap;")
    op.create_index(
        "bookings_no_overlap",
        "bookings",
        ["resource_id", sa.text("tstzrange(starts_at, ends_at, '[)')")],
        postgresql_using="gist",
        postgresql_where=sa.text("status IN ('pending', 'confirmed')"),
    )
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
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist;")
    op.drop_index("bookings_no_overlap", table_name="bookings")
    op.execute("""
        ALTER TABLE bookings
        ADD CONSTRAINT bookings_no_overlap
        EXCLUDE USING gist (
            resource_id WITH =,
            tstzrange(starts_at, ends_at, '[)') WITH &&
        )
        WHERE (status IN ('pending', 'confirmed'));
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE bookings DROP CONSTRAINT bookings_no_overlap;")
    op.create_index(
        "bookings_no_overlap",
        "bookings",
        ["resource_id", sa.text("tstzrange(starts_at, ends_at, '[)')")],
        postgresql_using="gist",
        postgresql_where=sa.text("status IN ('pending', 'confirmed')"),
    )
