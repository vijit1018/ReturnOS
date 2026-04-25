from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import User
from returnos.models.enums import UserRole


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: str) -> User | None:
    result = await session.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def count_users_by_role(session: AsyncSession, role: UserRole) -> int:
    result = await session.execute(select(func.count(User.id)).where(User.role == role))
    return int(result.scalar_one())


async def create_user(session: AsyncSession, user: User) -> User:
    session.add(user)
    await session.flush()
    await session.refresh(user)
    return user
