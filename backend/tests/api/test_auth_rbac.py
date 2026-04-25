import pytest


async def _register_user(client, email: str, password: str, role: str, headers: dict | None = None):
    return await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "role": role},
        headers=headers or {},
    )


async def _login(client, email: str, password: str) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    payload = response.json()
    return {"Authorization": f"Bearer {payload['access_token']}"}


async def _bootstrap_admin(client) -> dict[str, str]:
    response = await _register_user(client, "admin@returnos.dev", "changeme123", "admin")
    assert response.status_code == 201
    return await _login(client, "admin@returnos.dev", "changeme123")


async def _create_order(client, headers: dict[str, str]) -> dict:
    response = await client.post(
        "/api/v1/orders",
        headers=headers,
        json={
            "external_order_id": "ord-rbac-1001",
            "customer_name": "RBAC Tester",
            "customer_email": "rbac@example.com",
            "currency": "USD",
            "total_amount": 220,
            "items": [
                {
                    "sku": "SKU-RBAC-001",
                    "product_name": "Travel Backpack",
                    "quantity": 1,
                    "unit_price": 140,
                    "metadata": {},
                },
                {
                    "sku": "SKU-RBAC-002",
                    "product_name": "Packing Cubes",
                    "quantity": 2,
                    "unit_price": 40,
                    "metadata": {},
                },
            ],
            "metadata": {"channel": "ops"},
        },
    )
    assert response.status_code == 201
    return response.json()


async def _create_return(client, headers: dict[str, str], order: dict) -> dict:
    response = await client.post(
        "/api/v1/returns",
        headers=headers,
        json={
            "order_id": order["id"],
            "requested_by": order["customer_email"],
            "reason_summary": "Damaged packaging and missing accessory",
            "items": [
                {"order_item_id": order["items"][0]["id"], "quantity_requested": 1},
                {"order_item_id": order["items"][1]["id"], "quantity_requested": 1},
            ],
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.mark.asyncio
async def test_public_registration_bootstraps_first_admin_only(client):
    first_admin_response = await _register_user(client, "admin@returnos.dev", "changeme123", "admin")
    assert first_admin_response.status_code == 201

    second_admin_response = await _register_user(client, "ops-admin@returnos.dev", "changeme123", "admin")
    assert second_admin_response.status_code == 403
    assert second_admin_response.json()["detail"] == "Only admins can create additional admin accounts"


@pytest.mark.asyncio
async def test_admin_can_create_additional_admin_accounts(client):
    admin_headers = await _bootstrap_admin(client)

    response = await _register_user(
        client,
        "second-admin@returnos.dev",
        "changeme123",
        "admin",
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["role"] == "admin"


@pytest.mark.asyncio
async def test_reviewer_can_operate_returns_but_cannot_trigger_refunds(client):
    admin_headers = await _bootstrap_admin(client)

    reviewer_response = await _register_user(client, "reviewer@returnos.dev", "changeme123", "reviewer")
    assert reviewer_response.status_code == 201
    reviewer_headers = await _login(client, "reviewer@returnos.dev", "changeme123")

    order = await _create_order(client, admin_headers)
    return_request = await _create_return(client, admin_headers, order)

    review_response = await client.patch(
        f"/api/v1/returns/{return_request['id']}/review",
        headers=reviewer_headers,
        json={
            "status": "partially_approved",
            "items": [
                {
                    "return_item_id": return_request["items"][0]["id"],
                    "quantity_approved": 1,
                    "refund_status": "approved",
                    "refund_amount": 100,
                },
                {
                    "return_item_id": return_request["items"][1]["id"],
                    "quantity_approved": 1,
                    "refund_status": "partially_refunded",
                    "refund_amount": 20,
                },
            ],
        },
    )
    assert review_response.status_code == 200

    assess_response = await client.post(
        f"/api/v1/returns/{return_request['id']}/risk-assess",
        headers=reviewer_headers,
    )
    assert assess_response.status_code == 200

    refund_forbidden_response = await client.post(
        f"/api/v1/returns/{return_request['id']}/refunds",
        headers=reviewer_headers,
        json={"idempotency_key": "reviewer-refund-attempt"},
    )
    assert refund_forbidden_response.status_code == 403
    assert refund_forbidden_response.json()["detail"] == "Insufficient permissions. Required role: admin"

    refund_allowed_response = await client.post(
        f"/api/v1/returns/{return_request['id']}/refunds",
        headers=admin_headers,
        json={"idempotency_key": "admin-refund-attempt"},
    )
    assert refund_allowed_response.status_code == 200
