from fastapi import APIRouter, Depends

from returnos.api.deps import DbSession, get_current_user
from returnos.schemas.orders import OrderCreate, OrderRead
from returnos.services import create_order_service, reconcile_refund_service

router = APIRouter()


@router.post("/orders/import", response_model=OrderRead)
async def import_order(payload: OrderCreate, session: DbSession, user=Depends(get_current_user)) -> OrderRead:
    order = await create_order_service(session, payload, actor_id=user.id)
    await session.commit()
    return order


@router.post("/refunds/callback/{refund_id}")
async def reconcile_refund(refund_id: str, session: DbSession, user=Depends(get_current_user)) -> dict[str, str]:
    await reconcile_refund_service(session, refund_id, actor_id=user.id)
    await session.commit()
    return {"status": "reconciled"}
