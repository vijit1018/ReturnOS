# ReturnOS Architecture

ReturnOS is a full-stack application with a clear `frontend/` and `backend/` split. The backend owns domain rules, persistence, fraud scoring, and refund safety. The frontend provides an operations dashboard for reviewers and admins.

## System Diagram

```mermaid
flowchart LR
    reactUi[ReactFrontend] --> apiGateway[FastAPIApp]
    apiGateway --> authSvc[AuthService]
    apiGateway --> orderSvc[OrderService]
    apiGateway --> returnSvc[ReturnService]
    apiGateway --> riskSvc[RiskService]
    apiGateway --> refundSvc[RefundOrchestrator]
    orderSvc --> postgres[(Postgres)]
    returnSvc --> postgres
    riskSvc --> postgres
    refundSvc --> postgres
    refundSvc --> redis[(Redis)]
    refundSvc --> outboxTbl[OutboxEvents]
    apiGateway --> metrics[PrometheusMetrics]
```

## Backend Layers

- `api`: FastAPI routers and request dependencies
- `schemas`: request and response contracts
- `models`: SQLAlchemy entities
- `services`: business rules and orchestration
- `repositories`: database access helpers
- `core`: config, security, and logging

## Key Design Decisions

1. Item-level returns are first-class entities to support partial approval and partial refunds.
2. Fraud scoring is rule-based and explainable for interview clarity and fast iteration.
3. Refund orchestration uses idempotency keys and an outbox table so retries remain safe.
4. Audit logs capture every business-critical state change.
