from datetime import datetime

from pydantic import BaseModel, Field

from returnos.models.enums import RefundStatus


class RefundCreate(BaseModel):
    idempotency_key: str = Field(min_length=8)


class RefundLineItemRead(BaseModel):
    id: str
    return_item_id: str
    approved_amount: float
    reason: str

    model_config = {"from_attributes": True}


class RefundRead(BaseModel):
    id: str
    return_request_id: str
    idempotency_key: str
    status: RefundStatus
    total_amount: float
    provider_ref: str | None
    created_at: datetime
    updated_at: datetime
    line_items: list[RefundLineItemRead]

    model_config = {"from_attributes": True}
