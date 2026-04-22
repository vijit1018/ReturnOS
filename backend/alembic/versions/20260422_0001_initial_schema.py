"""initial schema

Revision ID: 20260422_0001
Revises:
Create Date: 2026-04-22 23:59:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260422_0001"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


user_role = sa.Enum("admin", "reviewer", name="userrole")
order_status = sa.Enum("created", "imported", name="orderstatus")
return_status = sa.Enum(
    "requested",
    "under_review",
    "approved",
    "partially_approved",
    "rejected",
    "in_transit",
    "received",
    "inspected",
    "refund_pending",
    "refunded",
    "closed",
    name="returnrequeststatus",
)
item_condition = sa.Enum("pending", "good", "damaged", "used", "rejected", name="itemconditionstatus")
item_refund = sa.Enum(
    "not_eligible",
    "pending",
    "approved",
    "partially_refunded",
    "refunded",
    "rejected",
    name="itemrefundstatus",
)
risk_decision = sa.Enum("approve", "review", "deny", name="riskdecision")
refund_status = sa.Enum(
    "pending",
    "queued",
    "processing",
    "succeeded",
    "failed",
    "reconciled",
    name="refundstatus",
)
outbox_status = sa.Enum("pending", "processed", "failed", name="outboxstatus")


def upgrade() -> None:
    bind = op.get_bind()
    user_role.create(bind, checkfirst=True)
    order_status.create(bind, checkfirst=True)
    return_status.create(bind, checkfirst=True)
    item_condition.create(bind, checkfirst=True)
    item_refund.create(bind, checkfirst=True)
    risk_decision.create(bind, checkfirst=True)
    refund_status.create(bind, checkfirst=True)
    outbox_status.create(bind, checkfirst=True)

    op.create_table(
        "user",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_user_email", "user", ["email"], unique=True)

    op.create_table(
        "order",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("external_order_id", sa.String(length=255), nullable=False),
        sa.Column("customer_name", sa.String(length=255), nullable=False),
        sa.Column("customer_email", sa.String(length=255), nullable=False),
        sa.Column("currency", sa.String(length=12), nullable=False),
        sa.Column("total_amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", order_status, nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_order_external_order_id", "order", ["external_order_id"], unique=True)

    op.create_table(
        "orderitem",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("order_id", sa.String(length=36), sa.ForeignKey("order.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sku", sa.String(length=100), nullable=False),
        sa.Column("product_name", sa.String(length=255), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
    )
    op.create_index("ix_orderitem_order_id", "orderitem", ["order_id"], unique=False)

    op.create_table(
        "returnrequest",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("order_id", sa.String(length=36), sa.ForeignKey("order.id", ondelete="CASCADE"), nullable=False),
        sa.Column("requested_by", sa.String(length=255), nullable=False),
        sa.Column("reason_summary", sa.Text(), nullable=False),
        sa.Column("status", return_status, nullable=False),
        sa.Column("risk_decision", risk_decision, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_returnrequest_order_id", "returnrequest", ["order_id"], unique=False)
    op.create_index("ix_returnrequest_status", "returnrequest", ["status"], unique=False)

    op.create_table(
        "returnitem",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "return_request_id",
            sa.String(length=36),
            sa.ForeignKey("returnrequest.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "order_item_id",
            sa.String(length=36),
            sa.ForeignKey("orderitem.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("quantity_requested", sa.Integer(), nullable=False),
        sa.Column("quantity_approved", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("condition_status", item_condition, nullable=False),
        sa.Column("refund_status", item_refund, nullable=False),
        sa.Column("refund_amount", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("inspection_notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_returnitem_order_item_id", "returnitem", ["order_item_id"], unique=False)
    op.create_index("ix_returnitem_return_request_id", "returnitem", ["return_request_id"], unique=False)

    op.create_table(
        "riskassessment",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "return_request_id",
            sa.String(length=36),
            sa.ForeignKey("returnrequest.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("decision", risk_decision, nullable=False),
        sa.Column("ruleset_version", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_riskassessment_return_request_id", "riskassessment", ["return_request_id"], unique=False)

    op.create_table(
        "risksignal",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "risk_assessment_id",
            sa.String(length=36),
            sa.ForeignKey("riskassessment.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("signal_type", sa.String(length=120), nullable=False),
        sa.Column("signal_value", sa.JSON(), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
    )
    op.create_index("ix_risksignal_risk_assessment_id", "risksignal", ["risk_assessment_id"], unique=False)

    op.create_table(
        "refund",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "return_request_id",
            sa.String(length=36),
            sa.ForeignKey("returnrequest.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("idempotency_key", sa.String(length=255), nullable=False),
        sa.Column("status", refund_status, nullable=False),
        sa.Column("total_amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("provider_ref", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_refund_idempotency_key", "refund", ["idempotency_key"], unique=True)
    op.create_index("ix_refund_return_request_id", "refund", ["return_request_id"], unique=False)

    op.create_table(
        "refundlineitem",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("refund_id", sa.String(length=36), sa.ForeignKey("refund.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "return_item_id",
            sa.String(length=36),
            sa.ForeignKey("returnitem.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("approved_amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
    )
    op.create_index("ix_refundlineitem_refund_id", "refundlineitem", ["refund_id"], unique=False)
    op.create_index("ix_refundlineitem_return_item_id", "refundlineitem", ["return_item_id"], unique=False)

    op.create_table(
        "outboxevent",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("aggregate_type", sa.String(length=120), nullable=False),
        sa.Column("aggregate_id", sa.String(length=36), nullable=False),
        sa.Column("event_type", sa.String(length=120), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("status", outbox_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_outboxevent_aggregate_id", "outboxevent", ["aggregate_id"], unique=False)

    op.create_table(
        "auditlog",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("actor_id", sa.String(length=36), nullable=True),
        sa.Column("entity_type", sa.String(length=120), nullable=False),
        sa.Column("entity_id", sa.String(length=36), nullable=False),
        sa.Column("action", sa.String(length=120), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_auditlog_entity_id", "auditlog", ["entity_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_auditlog_entity_id", table_name="auditlog")
    op.drop_table("auditlog")
    op.drop_index("ix_outboxevent_aggregate_id", table_name="outboxevent")
    op.drop_table("outboxevent")
    op.drop_index("ix_refundlineitem_return_item_id", table_name="refundlineitem")
    op.drop_index("ix_refundlineitem_refund_id", table_name="refundlineitem")
    op.drop_table("refundlineitem")
    op.drop_index("ix_refund_return_request_id", table_name="refund")
    op.drop_index("ix_refund_idempotency_key", table_name="refund")
    op.drop_table("refund")
    op.drop_index("ix_risksignal_risk_assessment_id", table_name="risksignal")
    op.drop_table("risksignal")
    op.drop_index("ix_riskassessment_return_request_id", table_name="riskassessment")
    op.drop_table("riskassessment")
    op.drop_index("ix_returnitem_return_request_id", table_name="returnitem")
    op.drop_index("ix_returnitem_order_item_id", table_name="returnitem")
    op.drop_table("returnitem")
    op.drop_index("ix_returnrequest_status", table_name="returnrequest")
    op.drop_index("ix_returnrequest_order_id", table_name="returnrequest")
    op.drop_table("returnrequest")
    op.drop_index("ix_orderitem_order_id", table_name="orderitem")
    op.drop_table("orderitem")
    op.drop_index("ix_order_external_order_id", table_name="order")
    op.drop_table("order")
    op.drop_index("ix_user_email", table_name="user")
    op.drop_table("user")

    bind = op.get_bind()
    outbox_status.drop(bind, checkfirst=True)
    refund_status.drop(bind, checkfirst=True)
    risk_decision.drop(bind, checkfirst=True)
    item_refund.drop(bind, checkfirst=True)
    item_condition.drop(bind, checkfirst=True)
    return_status.drop(bind, checkfirst=True)
    order_status.drop(bind, checkfirst=True)
    user_role.drop(bind, checkfirst=True)
