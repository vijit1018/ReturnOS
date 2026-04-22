from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    REVIEWER = "reviewer"


class OrderStatus(StrEnum):
    CREATED = "created"
    IMPORTED = "imported"


class ReturnRequestStatus(StrEnum):
    REQUESTED = "requested"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    PARTIALLY_APPROVED = "partially_approved"
    REJECTED = "rejected"
    IN_TRANSIT = "in_transit"
    RECEIVED = "received"
    INSPECTED = "inspected"
    REFUND_PENDING = "refund_pending"
    REFUNDED = "refunded"
    CLOSED = "closed"


class ItemConditionStatus(StrEnum):
    PENDING = "pending"
    GOOD = "good"
    DAMAGED = "damaged"
    USED = "used"
    REJECTED = "rejected"


class ItemRefundStatus(StrEnum):
    NOT_ELIGIBLE = "not_eligible"
    PENDING = "pending"
    APPROVED = "approved"
    PARTIALLY_REFUNDED = "partially_refunded"
    REFUNDED = "refunded"
    REJECTED = "rejected"


class RiskDecision(StrEnum):
    APPROVE = "approve"
    REVIEW = "review"
    DENY = "deny"


class RefundStatus(StrEnum):
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    RECONCILED = "reconciled"


class OutboxStatus(StrEnum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"
