# API Specification

All endpoints are versioned under `/api/v1`.

## Auth

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

## Orders

- `POST /orders`
- `GET /orders`
- `GET /orders/{order_id}`

## Returns

- `POST /returns`
- `GET /returns`
- `GET /returns/{return_id}`
- `PATCH /returns/{return_id}/review`
- `PATCH /returns/{return_id}/inspection`
- `PATCH /returns/{return_id}/status`

## Risk

- `POST /returns/{return_id}/risk-assess`
- `GET /returns/{return_id}/risk`

## Refunds

- `POST /returns/{return_id}/refunds`
- `GET /refunds/{refund_id}`
- `GET /returns/{return_id}/refunds`

## Events

- `GET /returns/{return_id}/events`

## Webhooks

- `POST /webhooks/orders/import`
- `POST /webhooks/refunds/callback`
