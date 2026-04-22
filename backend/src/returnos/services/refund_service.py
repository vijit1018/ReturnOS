from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import OutboxEvent, Refund, RefundLineItem
from returnos.models.enums import (
    ItemRefundStatus,
    OutboxStatus,
    RefundStatus,
    ReturnRequestStatus,
)
from returnos.repositories import get_refund_by_idempotency_key, get_return
from returnos.schemas.refunds import RefundCreate
from returnos.services.audit_service import record_audit_event


async def create_refund_service(
    session: AsyncSession,
    return_id: str,
    payload: RefundCreate,
    actor_id: str | None,
) -> Refund:
    existing = await get_refund_by_idempotency_key(session, payload.idempotency_key)
    if existing:
        return existing

    return_request = await get_return(session, return_id)
    if not return_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")

    eligible_items = [
        item
        for item in return_request.items
        if item.refund_status
        in {
            ItemRefundStatus.APPROVED,
            ItemRefundStatus.PARTIALLY_REFUNDED,
        }
        and float(item.refund_amount or 0) > 0
    ]
    if not eligible_items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No refundable items available")

    total_amount = round(sum(float(item.refund_amount) for item in eligible_items), 2)
    refund = Refund(
        return_request_id=return_request.id,
        idempotency_key=payload.idempotency_key,
        status=RefundStatus.QUEUED,
        total_amount=total_amount,
        line_items=[
            RefundLineItem(
                return_item_id=item.id,
                approved_amount=float(item.refund_amount),
                reason="Approved refund amount for return item",
            )
            for item in eligible_items
        ],
    )
    session.add(refund)
    await session.flush()

    outbox_event = OutboxEvent(
        aggregate_type="refund",
        aggregate_id=refund.id,
        event_type="refund.requested",
        payload={"refund_id": refund.id, "return_request_id": return_request.id, "amount": total_amount},
        status=OutboxStatus.PENDING,
    )
    session.add(outbox_event)

    return_request.status = ReturnRequestStatus.REFUND_PENDING
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="refund",
        entity_id=refund.id,
        action="refund_requested",
        metadata={"return_request_id": return_request.id, "amount": total_amount},
    )
    return refund


async def process_pending_outbox_events(session: AsyncSession) -> None:
    from sqlalchemy import select

    result = await session.execute(select(OutboxEvent).where(OutboxEvent.status == OutboxStatus.PENDING))
    events = list(result.scalars().all())
    for event in events:
        if event.event_type == "refund.requested":
            refund = await session.get(Refund, event.aggregate_id)
            if refund:
                refund.status = RefundStatus.SUCCEEDED
                refund.provider_ref = f"simulated-{refund.id[:8]}"
        event.status = OutboxStatus.PROCESSED
        event.processed_at = datetime.now(UTC)


async def reconcile_refund_service(session: AsyncSession, refund_id: str, actor_id: str | None) -> Refund:
    refund = await session.get(Refund, refund_id)
    if not refund:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Refund not found")

    refund.status = RefundStatus.RECONCILED
    return_request = await get_return(session, refund.return_request_id)
    if return_request:
        return_request.status = ReturnRequestStatus.REFUNDED

    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="refund",
        entity_id=refund.id,
        action="refund_reconciled",
        metadata={"provider_ref": refund.provider_ref},
    )
    return refund
