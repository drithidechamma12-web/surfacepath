from datetime import datetime

from pydantic import BaseModel


class FindingOut(BaseModel):
    id: int
    asset_id: int
    service_id: int | None
    title: str
    description: str | None
    severity: str
    evidence: str | None
    confidence: str | None
    recommendation: str | None
    source: str | None
    cve_id: str | None
    references_json: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
