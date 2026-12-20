from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.db.models import Role, User
from app.db.session import SessionLocal
from app.services.auth_service import hash_password

USERS = [
    ("alice", "alice-secret", Role.employee),
    ("bob", "bob-secret", Role.employee),
    ("admin", "admin-secret", Role.admin),
]


async def main() -> None:
    async with SessionLocal() as session:
        for login, password, role in USERS:
            result = await session.execute(select(User).where(User.login == login))
            user = result.scalar_one_or_none()
            if user is None:
                session.add(User(login=login, password_hash=hash_password(password), role=role))
            else:
                user.password_hash = hash_password(password)
                user.role = role
        await session.commit()
    print("seeded")


if __name__ == "__main__":
    asyncio.run(main())
