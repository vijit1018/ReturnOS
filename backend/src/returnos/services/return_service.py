from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import ReturnItem, ReturnRequest
from returnos.models.enums import (
    ItemRefundStatus,
    ReturnRequestStatus,
)
from returnos.repositories import get_order, get_return
from returnos.schemas.returns import (
    ReturnCreate,
    ReturnInspectionUpdate,
    ReturnReviewUpdate,
    ReturnStatusUpdate,
)
from returnos.services.audit_service import record_audit_event


async def create_return_service(session: AsyncSession, payload: ReturnCreate, actor_id: str | None) -> ReturnRequest:
    order = await get_order(session, payload.order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    order_items = {item.id: item for item in order.items}
    requested_items: list[ReturnItem] = []
    for item in payload.items:
        order_item = order_items.get(item.order_item_id)
        if not order_item:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid order item selected")
        if item.quantity_requested > order_item.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Requested quantity exceeds ordered quantity")
        requested_items.append(
            ReturnItem(
                order_item_id=order_item.id,
                quantity_requested=item.quantity_requested,
                refund_status=ItemRefundStatus.PENDING,
            )
        )

    return_request = ReturnRequest(
        order_id=order.id,
        requested_by=payload.requested_by,
        reason_summary=payload.reason_summary,
        status=ReturnRequestStatus.REQUESTED,
        items=requested_items,
    )
    session.add(return_request)
    await session.flush()
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="return_request",
        entity_id=return_request.id,
        action="created",
        metadata={"order_id": order.id, "item_count": len(requested_items)},
    )
    return await get_return(session, return_request.id)


async def review_return_service(
    session: AsyncSession, return_id: str, payload: ReturnReviewUpdate, actor_id: str | None
) -> ReturnRequest:
    return_request = await get_return(session, return_id)
    if not return_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")

    item_map = {item.id: item for item in return_request.items}
    for update in payload.items:
        return_item = item_map.get(update.return_item_id)
        if not return_item:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid return item")
        if update.quantity_approved > return_item.quantity_requested:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Approved quantity exceeds requested quantity")
        return_item.quantity_approved = update.quantity_approved
        return_item.refund_status = update.refund_status
        return_item.refund_amount = update.refund_amount

    return_request.status = payload.status
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="return_request",
        entity_id=return_request.id,
        action="reviewed",
        metadata={"status": payload.status.value},
    )
    return return_request


async def inspect_return_service(
    session: AsyncSession, return_id: str, payload: ReturnInspectionUpdate, actor_id: str | None
) -> ReturnRequest:
    return_request = await get_return(session, return_id)
    if not return_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")

    item_map = {item.id: item for item in return_request.items}
    for update in payload.items:
        return_item = item_map.get(update.return_item_id)
        if not return_item:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid return item")
        return_item.condition_status = update.condition_status
        return_item.inspection_notes = update.inspection_notes

    return_request.status = payload.status
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="return_request",
        entity_id=return_request.id,
        action="inspected",
        metadata={"status": payload.status.value},
    )
    return return_request


async def update_return_status_service(
    session: AsyncSession, return_id: str, payload: ReturnStatusUpdate, actor_id: str | None
) -> ReturnRequest:
    return_request = await get_return(session, return_id)
    if not return_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")

    return_request.status = payload.status
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="return_request",
        entity_id=return_request.id,
        action="status_updated",
        metadata={"status": payload.status.value},
    )
    return return_request
