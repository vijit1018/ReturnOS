from dataclasses import dataclass

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.models import ReturnRequest, RiskAssessment, RiskSignal
from returnos.models.enums import ItemConditionStatus, RiskDecision
from returnos.repositories import get_return
from returnos.services.audit_service import record_audit_event


@dataclass
class RiskSignalCandidate:
    signal_type: str
    weight: float
    explanation: str
    signal_value: dict


def _decide(score: float) -> RiskDecision:
    if score >= 0.75:
        return RiskDecision.DENY
    if score >= 0.4:
        return RiskDecision.REVIEW
    return RiskDecision.APPROVE


async def assess_return_service(
    session: AsyncSession, return_id: str, actor_id: str | None
) -> RiskAssessment:
    return_request = await get_return(session, return_id)
    if not return_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Return request not found")

    signals: list[RiskSignalCandidate] = []
    total_requested_qty = sum(item.quantity_requested for item in return_request.items)
    total_refund_amount = sum(float(item.refund_amount or 0) for item in return_request.items)
    high_value_items = [item for item in return_request.items if float(item.refund_amount or 0) >= 100]

    if total_requested_qty >= 3:
        signals.append(
            RiskSignalCandidate(
                signal_type="bulk_return_request",
                weight=0.2,
                explanation="High item count in a single return request can indicate abuse.",
                signal_value={"quantity_requested": total_requested_qty},
            )
        )

    if high_value_items:
        signals.append(
            RiskSignalCandidate(
                signal_type="high_value_return",
                weight=0.3,
                explanation="High-value items increase refund exposure and deserve tighter review.",
                signal_value={"item_count": len(high_value_items)},
            )
        )

    if "damaged" in return_request.reason_summary.lower():
        signals.append(
            RiskSignalCandidate(
                signal_type="damage_claim",
                weight=0.25,
                explanation="Damage-related claims are routed for closer verification.",
                signal_value={"reason_summary": return_request.reason_summary},
            )
        )

    inspected_used = [item for item in return_request.items if item.condition_status == ItemConditionStatus.USED]
    if inspected_used:
        signals.append(
            RiskSignalCandidate(
                signal_type="used_item_detected",
                weight=0.35,
                explanation="Used items reduce confidence in a full refund outcome.",
                signal_value={"count": len(inspected_used)},
            )
        )

    previous_return_count = await session.scalar(
        select(func.count(ReturnRequest.id)).where(
            ReturnRequest.requested_by == return_request.requested_by,
            ReturnRequest.id != return_request.id,
        )
    )
    if previous_return_count:
        signals.append(
            RiskSignalCandidate(
                signal_type="repeat_requester",
                weight=0.15,
                explanation="Repeat returners are monitored for elevated fraud risk.",
                signal_value={"requester": return_request.requested_by},
            )
        )

    score = min(sum(signal.weight for signal in signals), 1.0)
    decision = _decide(score)
    assessment = RiskAssessment(
        return_request_id=return_request.id,
        score=score,
        decision=decision,
        ruleset_version="v1",
        signals=[
            RiskSignal(
                signal_type=signal.signal_type,
                weight=signal.weight,
                explanation=signal.explanation,
                signal_value={**signal.signal_value, "refund_amount": total_refund_amount},
            )
            for signal in signals
        ],
    )
    session.add(assessment)
    return_request.risk_decision = decision
    await session.flush()
    await record_audit_event(
        session,
        actor_id=actor_id,
        entity_type="return_request",
        entity_id=return_request.id,
        action="risk_assessed",
        metadata={"score": score, "decision": decision.value},
    )
    return assessment
