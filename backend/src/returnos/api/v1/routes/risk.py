from fastapi import APIRouter, Depends, HTTPException

from returnos.api.deps import DbSession, require_roles
from returnos.models.enums import UserRole
from returnos.repositories import get_return
from returnos.schemas.risk import RiskAssessmentRead
from returnos.services import assess_return_service

router = APIRouter()


@router.post("/{return_id}/risk-assess", response_model=RiskAssessmentRead)
async def assess_return(
    return_id: str,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> RiskAssessmentRead:
    assessment = await assess_return_service(session, return_id, actor_id=user.id)
    await session.commit()
    return assessment


@router.get("/{return_id}/risk", response_model=RiskAssessmentRead)
async def get_risk(
    return_id: str,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> RiskAssessmentRead:
    _ = user
    return_request = await get_return(session, return_id)
    if not return_request or not return_request.risk_assessments:
        raise HTTPException(status_code=404, detail="Risk assessment not found")
    return sorted(return_request.risk_assessments, key=lambda item: item.created_at, reverse=True)[0]
