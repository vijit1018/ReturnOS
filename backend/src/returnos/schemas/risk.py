from datetime import datetime

from pydantic import BaseModel

from returnos.models.enums import RiskDecision


class RiskSignalRead(BaseModel):
    signal_type: str
    signal_value: dict
    weight: float
    explanation: str

    model_config = {"from_attributes": True}


class RiskAssessmentRead(BaseModel):
    id: str
    return_request_id: str
    score: float
    decision: RiskDecision
    ruleset_version: str
    created_at: datetime
    signals: list[RiskSignalRead]

    model_config = {"from_attributes": True}
