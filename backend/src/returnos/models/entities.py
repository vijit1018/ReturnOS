from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from returnos.db.base import Base
from returnos.models.enums import (
    ItemConditionStatus,
    ItemRefundStatus,
    OrderStatus,
    OutboxStatus,
    RefundStatus,
    ReturnRequestStatus,
    RiskDecision,
    UserRole,
)


def generate_id() -> str:
    return str(uuid4())


class User(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.ADMIN)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))


class Order(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    external_order_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    customer_name: Mapped[str] = mapped_column(String(255))
    customer_email: Mapped[str] = mapped_column(String(255))
    currency: Mapped[str] = mapped_column(String(12), default="USD")
    total_amount: Mapped[float] = mapped_column(Numeric(10, 2))
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default=OrderStatus.CREATED)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    returns: Mapped[list["ReturnRequest"]] = relationship(back_populates="order")


class OrderItem(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    order_id: Mapped[str] = mapped_column(ForeignKey("order.id", ondelete="CASCADE"), index=True)
    sku: Mapped[str] = mapped_column(String(100))
    product_name: Mapped[str] = mapped_column(String(255))
    quantity: Mapped[int]
    unit_price: Mapped[float] = mapped_column(Numeric(10, 2))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    order: Mapped[Order] = relationship(back_populates="items")
    return_items: Mapped[list["ReturnItem"]] = relationship(back_populates="order_item")


class ReturnRequest(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    order_id: Mapped[str] = mapped_column(ForeignKey("order.id", ondelete="CASCADE"), index=True)
    requested_by: Mapped[str] = mapped_column(String(255))
    reason_summary: Mapped[str] = mapped_column(Text)
    status: Mapped[ReturnRequestStatus] = mapped_column(
        Enum(ReturnRequestStatus),
        default=ReturnRequestStatus.REQUESTED,
        index=True,
    )
    risk_decision: Mapped[RiskDecision | None] = mapped_column(Enum(RiskDecision), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    order: Mapped[Order] = relationship(back_populates="returns")
    items: Mapped[list["ReturnItem"]] = relationship(back_populates="return_request", cascade="all, delete-orphan")
    risk_assessments: Mapped[list["RiskAssessment"]] = relationship(back_populates="return_request")
    refunds: Mapped[list["Refund"]] = relationship(back_populates="return_request")


class ReturnItem(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    return_request_id: Mapped[str] = mapped_column(ForeignKey("returnrequest.id", ondelete="CASCADE"), index=True)
    order_item_id: Mapped[str] = mapped_column(ForeignKey("orderitem.id", ondelete="RESTRICT"), index=True)
    quantity_requested: Mapped[int]
    quantity_approved: Mapped[int] = mapped_column(default=0)
    condition_status: Mapped[ItemConditionStatus] = mapped_column(
        Enum(ItemConditionStatus),
        default=ItemConditionStatus.PENDING,
    )
    refund_status: Mapped[ItemRefundStatus] = mapped_column(
        Enum(ItemRefundStatus),
        default=ItemRefundStatus.PENDING,
    )
    refund_amount: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    inspection_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    return_request: Mapped[ReturnRequest] = relationship(back_populates="items")
    order_item: Mapped[OrderItem] = relationship(back_populates="return_items")
    refund_lines: Mapped[list["RefundLineItem"]] = relationship(back_populates="return_item")


class RiskAssessment(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    return_request_id: Mapped[str] = mapped_column(ForeignKey("returnrequest.id", ondelete="CASCADE"), index=True)
    score: Mapped[float]
    decision: Mapped[RiskDecision] = mapped_column(Enum(RiskDecision))
    ruleset_version: Mapped[str] = mapped_column(String(64), default="v1")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    return_request: Mapped[ReturnRequest] = relationship(back_populates="risk_assessments")
    signals: Mapped[list["RiskSignal"]] = relationship(back_populates="assessment", cascade="all, delete-orphan")


class RiskSignal(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    risk_assessment_id: Mapped[str] = mapped_column(ForeignKey("riskassessment.id", ondelete="CASCADE"), index=True)
    signal_type: Mapped[str] = mapped_column(String(120))
    signal_value: Mapped[dict] = mapped_column(JSON, default=dict)
    weight: Mapped[float]
    explanation: Mapped[str] = mapped_column(Text)

    assessment: Mapped[RiskAssessment] = relationship(back_populates="signals")


class Refund(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    return_request_id: Mapped[str] = mapped_column(ForeignKey("returnrequest.id", ondelete="CASCADE"), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    status: Mapped[RefundStatus] = mapped_column(Enum(RefundStatus), default=RefundStatus.PENDING)
    total_amount: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    provider_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    return_request: Mapped[ReturnRequest] = relationship(back_populates="refunds")
    line_items: Mapped[list["RefundLineItem"]] = relationship(back_populates="refund", cascade="all, delete-orphan")


class RefundLineItem(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    refund_id: Mapped[str] = mapped_column(ForeignKey("refund.id", ondelete="CASCADE"), index=True)
    return_item_id: Mapped[str] = mapped_column(ForeignKey("returnitem.id", ondelete="CASCADE"), index=True)
    approved_amount: Mapped[float] = mapped_column(Numeric(10, 2))
    reason: Mapped[str] = mapped_column(Text)

    refund: Mapped[Refund] = relationship(back_populates="line_items")
    return_item: Mapped[ReturnItem] = relationship(back_populates="refund_lines")


class OutboxEvent(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    aggregate_type: Mapped[str] = mapped_column(String(120))
    aggregate_id: Mapped[str] = mapped_column(String(36), index=True)
    event_type: Mapped[str] = mapped_column(String(120))
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[OutboxStatus] = mapped_column(Enum(OutboxStatus), default=OutboxStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuditLog(Base):
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_id)
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    entity_type: Mapped[str] = mapped_column(String(120))
    entity_id: Mapped[str] = mapped_column(String(36), index=True)
    action: Mapped[str] = mapped_column(String(120))
    metadata_json: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
