from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ScanCreate(BaseModel):
    target: str = Field(min_length=1, max_length=255)
    profile: Literal["quick", "standard"] = "quick"


class ScanOut(BaseModel):
    id: int
    user_id: int
    target: str
    profile: str
    status: str
    progress: int
    error_message: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None

    model_config = {"from_attributes": True}
