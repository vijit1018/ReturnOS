import asyncio

from returnos.core.security import hash_password
from returnos.db.session import AsyncSessionLocal
from returnos.models import Order, OrderItem, ReturnItem, ReturnRequest, User
from returnos.models.enums import ItemRefundStatus, ReturnRequestStatus, UserRole
from returnos.services.audit_service import record_audit_event
from returnos.services.refund_service import create_refund_service, process_pending_outbox_events
from returnos.services.risk_service import assess_return_service


async def main() -> None:
    async with AsyncSessionLocal() as session:
        admin = User(
            email="admin@returnos.dev",
            hashed_password=hash_password("changeme123"),
            role=UserRole.ADMIN,
        )
        order = Order(
            external_order_id="demo-1001",
            customer_name="Vijit Tiwari",
            customer_email="vijit@example.com",
            currency="USD",
            total_amount=285,
            metadata_json={"channel": "demo"},
            items=[
                OrderItem(sku="SKU-100", product_name="Leather Jacket", quantity=1, unit_price=180),
                OrderItem(sku="SKU-101", product_name="Sneakers", quantity=1, unit_price=105),
            ],
        )
        session.add_all([admin, order])
        await session.flush()

        return_request = ReturnRequest(
            order_id=order.id,
            requested_by=order.customer_email,
            reason_summary="Damaged box and signs of wear",
            status=ReturnRequestStatus.PARTIALLY_APPROVED,
            items=[
                ReturnItem(
                    order_item_id=order.items[0].id,
                    quantity_requested=1,
                    quantity_approved=1,
                    refund_status=ItemRefundStatus.APPROVED,
                    refund_amount=160,
                ),
                ReturnItem(
                    order_item_id=order.items[1].id,
                    quantity_requested=1,
                    quantity_approved=1,
                    refund_status=ItemRefundStatus.PARTIALLY_REFUNDED,
                    refund_amount=60,
                ),
            ],
        )
        session.add(return_request)
        await session.flush()

        await record_audit_event(
            session,
            actor_id=admin.id,
            entity_type="return_request",
            entity_id=return_request.id,
            action="seeded_demo_case",
            metadata={"order_id": order.id},
        )

        await assess_return_service(session, return_request.id, actor_id=admin.id)
        await create_refund_service(
            session,
            return_request.id,
            payload=type("Payload", (), {"idempotency_key": "seed-demo-refund-1001"})(),
            actor_id=admin.id,
        )
        await process_pending_outbox_events(session)
        await session.commit()


if __name__ == "__main__":
    asyncio.run(main())
