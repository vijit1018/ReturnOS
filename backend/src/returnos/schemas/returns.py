from datetime import datetime

from pydantic import BaseModel, Field

from returnos.models.enums import (
    ItemConditionStatus,
    ItemRefundStatus,
    ReturnRequestStatus,
    RiskDecision,
)


class ReturnItemCreate(BaseModel):
    order_item_id: str
    quantity_requested: int = Field(gt=0)


class ReturnCreate(BaseModel):
    order_id: str
    requested_by: str
    reason_summary: str
    items: list[ReturnItemCreate]


class ReturnReviewItemUpdate(BaseModel):
    return_item_id: str
    quantity_approved: int = Field(ge=0)
    refund_status: ItemRefundStatus
    refund_amount: float = Field(ge=0)


class ReturnReviewUpdate(BaseModel):
    status: ReturnRequestStatus
    items: list[ReturnReviewItemUpdate]


class ReturnInspectionItemUpdate(BaseModel):
    return_item_id: str
    condition_status: ItemConditionStatus
    inspection_notes: str


class ReturnInspectionUpdate(BaseModel):
    status: ReturnRequestStatus
    items: list[ReturnInspectionItemUpdate]


class ReturnStatusUpdate(BaseModel):
    status: ReturnRequestStatus


class ReturnItemRead(BaseModel):
    id: str
    order_item_id: str
    quantity_requested: int
    quantity_approved: int
    condition_status: ItemConditionStatus
    refund_status: ItemRefundStatus
    refund_amount: float
    inspection_notes: str | None

    model_config = {"from_attributes": True}


class ReturnRead(BaseModel):
    id: str
    order_id: str
    requested_by: str
    reason_summary: str
    status: ReturnRequestStatus
    risk_decision: RiskDecision | None
    created_at: datetime
    updated_at: datetime
    items: list[ReturnItemRead]

    model_config = {"from_attributes": True}
