from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AuditLogRead(BaseModel):
    id: str
    actor_id: str | None
    entity_type: str
    entity_id: str
    action: str
    metadata: dict = Field(alias="metadata_json")
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
