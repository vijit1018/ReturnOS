# Database Schema

## Core Tables

- `users`: authentication and role management
- `orders`: imported or manually created merchant orders
- `order_items`: items attached to each order
- `return_requests`: return lifecycle for an order
- `return_items`: item-level review, inspection, and refund state
- `risk_assessments`: one risk evaluation snapshot per return run
- `risk_signals`: explainable reasons that contributed to a risk assessment
- `refunds`: refund orchestration records with idempotency tracking
- `refund_line_items`: refund amounts mapped to individual return items
- `outbox_events`: durable side-effect queue for refund and state-change events
- `audit_logs`: append-only business event trail

## Important Status Fields

### `return_requests.status`

- `requested`
- `under_review`
- `approved`
- `partially_approved`
- `rejected`
- `in_transit`
- `received`
- `inspected`
- `refund_pending`
- `refunded`
- `closed`

### `return_items.refund_status`

- `not_eligible`
- `pending`
- `approved`
- `partially_refunded`
- `refunded`
- `rejected`

### `refunds.status`

- `pending`
- `queued`
- `processing`
- `succeeded`
- `failed`
- `reconciled`

## Indexing Strategy

- Index `return_requests(status, created_at)`
- Index `return_items(return_request_id)`
- Index `risk_assessments(return_request_id, created_at desc)`
- Unique index `refunds(idempotency_key)`
- Index `outbox_events(status, created_at)`
