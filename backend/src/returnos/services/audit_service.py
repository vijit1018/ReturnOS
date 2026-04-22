from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import AuditLog


async def record_audit_event(
    session: AsyncSession,
    *,
    actor_id: str | None,
    entity_type: str,
    entity_id: str,
    action: str,
    metadata: dict,
) -> AuditLog:
    event = AuditLog(
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        metadata_json=metadata,
    )
    session.add(event)
    await session.flush()
    return event
