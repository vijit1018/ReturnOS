from fastapi import APIRouter, Depends, HTTPException

from returnos.api.deps import DbSession, require_roles
from returnos.models.enums import UserRole
from returnos.repositories import get_refund, list_refunds_for_return
from returnos.schemas.refunds import RefundCreate, RefundRead
from returnos.services import create_refund_service, process_pending_outbox_events

router = APIRouter()


@router.post("/returns/{return_id}/refunds", response_model=RefundRead)
async def create_refund(
    return_id: str,
    payload: RefundCreate,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN)),
) -> RefundRead:
    refund = await create_refund_service(session, return_id, payload, actor_id=user.id)
    await process_pending_outbox_events(session)
    await session.commit()
    return refund


@router.get("/refunds/{refund_id}", response_model=RefundRead)
async def get_refund_by_id(
    refund_id: str,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> RefundRead:
    _ = user
    refund = await get_refund(session, refund_id)
    if refund is None:
        raise HTTPException(status_code=404, detail="Refund not found")
    return refund


@router.get("/returns/{return_id}/refunds", response_model=list[RefundRead])
async def get_return_refunds(
    return_id: str,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> list[RefundRead]:
    _ = user
    return await list_refunds_for_return(session, return_id)
