from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from returnos.models import Refund


async def get_refund_by_idempotency_key(session: AsyncSession, idempotency_key: str) -> Refund | None:
    result = await session.execute(
        select(Refund).options(selectinload(Refund.line_items)).where(Refund.idempotency_key == idempotency_key)
    )
    return result.scalar_one_or_none()


async def get_refund(session: AsyncSession, refund_id: str) -> Refund | None:
    result = await session.execute(
        select(Refund).options(selectinload(Refund.line_items)).where(Refund.id == refund_id)
    )
    return result.scalar_one_or_none()


async def list_refunds_for_return(session: AsyncSession, return_request_id: str) -> list[Refund]:
    result = await session.execute(
        select(Refund)
        .options(selectinload(Refund.line_items))
        .where(Refund.return_request_id == return_request_id)
        .order_by(Refund.created_at.desc())
    )
    return list(result.scalars().all())
