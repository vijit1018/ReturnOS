from fastapi import APIRouter, Depends

from returnos.api.deps import DbSession, get_current_user
from returnos.repositories import list_events_for_entity
from returnos.schemas.events import AuditLogRead

router = APIRouter()


@router.get("/{return_id}/events", response_model=list[AuditLogRead])
async def get_return_events(
    return_id: str, session: DbSession, user=Depends(get_current_user)
) -> list[AuditLogRead]:
    _ = user
    return await list_events_for_entity(
        session, entity_type="return_request", entity_id=return_id
    )
