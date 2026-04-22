from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import Order, OrderItem
from returnos.models.enums import OrderStatus
from returnos.repositories import create_order, get_order_by_external_id
from returnos.schemas.orders import OrderCreate
from returnos.services.audit_service import record_audit_event


async def create_order_service(session: AsyncSession, payload: OrderCreate, actor_id: str | None) -> Order:
    existing = await get_order_by_external_id(session, payload.external_order_id)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order already exists")

    order = Order(
        external_order_id=payload.external_order_id,
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        currency=payload.currency,
        total_amount=payload.total_amount,
        status=OrderStatus.CREATED,
        metadata_json=payload.metadata,
        items=[
            OrderItem(
                sku=item.sku,
                product_name=item.product_name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                metadata_json=item.metadata,
            )
            for item in payload.items
        ],
    )
    order = await create_order(session, order)
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="order",
        entity_id=order.id,
        action="created",
        metadata={"external_order_id": order.external_order_id, "item_count": len(order.items)},
    )
    return order
