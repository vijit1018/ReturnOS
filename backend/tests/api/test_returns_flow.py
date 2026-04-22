import pytest


async def _register_and_login(client):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "admin@returnos.dev", "password": "changeme123", "role": "admin"},
    )
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@returnos.dev", "password": "changeme123"},
    )
    payload = response.json()
    return {"Authorization": f"Bearer {payload['access_token']}"}


@pytest.mark.asyncio
async def test_partial_return_and_idempotent_refund_flow(client):
    headers = await _register_and_login(client)

    order_response = await client.post(
        "/api/v1/orders",
        headers=headers,
        json={
            "external_order_id": "ord-1001",
            "customer_name": "Vijit Tiwari",
            "customer_email": "vijit@example.com",
            "currency": "USD",
            "total_amount": 220,
            "items": [
                {
                    "sku": "SKU-001",
                    "product_name": "Noise Cancelling Headphones",
                    "quantity": 1,
                    "unit_price": 150,
                    "metadata": {},
                },
                {
                    "sku": "SKU-002",
                    "product_name": "USB-C Cable",
                    "quantity": 2,
                    "unit_price": 35,
                    "metadata": {},
                },
            ],
            "metadata": {"channel": "web"},
        },
    )
    assert order_response.status_code == 201
    order = order_response.json()

    return_response = await client.post(
        "/api/v1/returns",
        headers=headers,
        json={
            "order_id": order["id"],
            "requested_by": "vijit@example.com",
            "reason_summary": "Damaged box and missing accessories",
            "items": [
                {"order_item_id": order["items"][0]["id"], "quantity_requested": 1},
                {"order_item_id": order["items"][1]["id"], "quantity_requested": 1},
            ],
        },
    )
    assert return_response.status_code == 201
    return_request = return_response.json()

    review_response = await client.patch(
        f"/api/v1/returns/{return_request['id']}/review",
        headers=headers,
        json={
            "status": "partially_approved",
            "items": [
                {
                    "return_item_id": return_request["items"][0]["id"],
                    "quantity_approved": 1,
                    "refund_status": "approved",
                    "refund_amount": 120,
                },
                {
                    "return_item_id": return_request["items"][1]["id"],
                    "quantity_approved": 1,
                    "refund_status": "partially_refunded",
                    "refund_amount": 15,
                },
            ],
        },
    )
    assert review_response.status_code == 200

    risk_response = await client.post(
        f"/api/v1/returns/{return_request['id']}/risk-assess",
        headers=headers,
    )
    assert risk_response.status_code == 200
    assert risk_response.json()["decision"] in {"review", "deny"}

    refund_response = await client.post(
        f"/api/v1/returns/{return_request['id']}/refunds",
        headers=headers,
        json={"idempotency_key": "refund-return-1001"},
    )
    assert refund_response.status_code == 200
    first_refund = refund_response.json()
    assert first_refund["total_amount"] == 135.0
    assert first_refund["status"] == "succeeded"

    duplicate_response = await client.post(
        f"/api/v1/returns/{return_request['id']}/refunds",
        headers=headers,
        json={"idempotency_key": "refund-return-1001"},
    )
    assert duplicate_response.status_code == 200
    assert duplicate_response.json()["id"] == first_refund["id"]
