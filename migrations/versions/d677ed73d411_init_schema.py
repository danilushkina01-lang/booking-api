"""init schema

Revision ID: d677ed73d411
Revises: 
Create Date: 2026-12-19 20:35:05.707426

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd677ed73d411'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Сначала включаем нужные расширения
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    # 2. Создаём таблицы (users, resources, bookings, idempotency_keys)
    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("login", sa.String(length=64), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(length=128), nullable=False),
        sa.Column("role", sa.Enum("employee", "admin", name="user_role"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    # ... остальные таблицы ...

    # 3. Seed-данные: хэширование делаем прямо в SQL через crypt() + gen_random_uuid()
    # bcrypt-хэш в PostgreSQL: crypt(password, gen_salt('bf'))
        # Seed-пользователи для локальной разработки
    users = [
        ("alice", "alice-secret", "employee"),
        ("bob", "bob-secret", "employee"),
        ("admin", "admin-secret", "admin"),
    ]

    for login, pwd, role in users:
        op.execute(
            "INSERT INTO users (id, login, password_hash, role) "
            f"VALUES (gen_random_uuid(), '{login}', crypt('{pwd}', gen_salt('bf')), '{role}') "
            "ON CONFLICT (login) DO NOTHING"
        )



    

def downgrade() -> None:
    """Downgrade schema."""
    pass
