from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import AuditLog


async def list_events_for_entity(
    session: AsyncSession, *, entity_type: str, entity_id: str
) -> list[AuditLog]:
    result = await session.execute(
        select(AuditLog)
        .where(AuditLog.entity_type == entity_type, AuditLog.entity_id == entity_id)
        .order_by(AuditLog.created_at.desc())
    )
    return list(result.scalars().all())
