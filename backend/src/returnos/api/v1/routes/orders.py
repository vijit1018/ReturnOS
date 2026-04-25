from fastapi import APIRouter, Depends, status

from returnos.api.deps import DbSession, require_roles
from returnos.models.enums import UserRole
from returnos.repositories import get_order, list_orders
from returnos.schemas.orders import OrderCreate, OrderRead
from returnos.services import create_order_service

router = APIRouter()


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreate,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN)),
) -> OrderRead:
    order = await create_order_service(session, payload, actor_id=user.id)
    await session.commit()
    return order


@router.get("", response_model=list[OrderRead])
async def get_orders(
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> list[OrderRead]:
    _ = user
    return await list_orders(session)


@router.get("/{order_id}", response_model=OrderRead)
async def get_order_by_id(
    order_id: str,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> OrderRead:
    _ = user
    order = await get_order(session, order_id)
    if order is None:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Order not found")
    return order
