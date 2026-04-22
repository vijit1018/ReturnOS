from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from returnos.models import Refund, ReturnRequest, RiskAssessment

RETURN_LOAD_OPTIONS = (
    selectinload(ReturnRequest.items),
    selectinload(ReturnRequest.risk_assessments).selectinload(RiskAssessment.signals),
    selectinload(ReturnRequest.refunds).selectinload(Refund.line_items),
)


async def create_return_request(session: AsyncSession, return_request: ReturnRequest) -> ReturnRequest:
    session.add(return_request)
    await session.flush()
    return await get_return(session, return_request.id)


async def list_returns(session: AsyncSession) -> list[ReturnRequest]:
    result = await session.execute(
        select(ReturnRequest)
        .options(*RETURN_LOAD_OPTIONS)
        .order_by(ReturnRequest.created_at.desc())
    )
    return list(result.scalars().all())


async def get_return(session: AsyncSession, return_id: str) -> ReturnRequest | None:
    result = await session.execute(
        select(ReturnRequest).options(*RETURN_LOAD_OPTIONS).where(ReturnRequest.id == return_id)
    )
    return result.scalar_one_or_none()
