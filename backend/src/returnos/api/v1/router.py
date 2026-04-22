from fastapi import APIRouter

from returnos.api.v1.routes import auth, events, health, orders, refunds, returns, risk, webhooks

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(orders.router, prefix="/orders", tags=["orders"])
api_router.include_router(returns.router, prefix="/returns", tags=["returns"])
api_router.include_router(risk.router, prefix="/returns", tags=["risk"])
api_router.include_router(refunds.router, tags=["refunds"])
api_router.include_router(events.router, prefix="/returns", tags=["events"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
