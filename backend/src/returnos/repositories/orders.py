from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from returnos.models import Order


async def create_order(session: AsyncSession, order: Order) -> Order:
    session.add(order)
    await session.flush()
    result = await session.execute(
        select(Order).options(selectinload(Order.items)).where(Order.id == order.id)
    )
    return result.scalar_one()


async def list_orders(session: AsyncSession) -> list[Order]:
    result = await session.execute(select(Order).options(selectinload(Order.items)).order_by(Order.created_at.desc()))
    return list(result.scalars().all())


async def get_order(session: AsyncSession, order_id: str) -> Order | None:
    result = await session.execute(
        select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    )
    return result.scalar_one_or_none()


async def get_order_by_external_id(session: AsyncSession, external_order_id: str) -> Order | None:
    result = await session.execute(select(Order).where(Order.external_order_id == external_order_id))
    return result.scalar_one_or_none()
