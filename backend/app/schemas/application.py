from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ApplicationCreate(BaseModel):
    job_id: UUID
    candidate_id: UUID
    resume_id: Optional[UUID] = None
    application_status: Optional[str] = Field(default="PENDING", pattern="^(PENDING|REVIEWED|SHORTLISTED|REJECTED|HIRED)$")


class ApplicationUpdate(BaseModel):
    application_status: Optional[str] = Field(
        default=None, pattern="^(PENDING|REVIEWED|SHORTLISTED|REJECTED|HIRED)$"
    )


class ApplicationResponse(BaseModel):
    id: UUID
    job_id: UUID
    candidate_id: UUID
    resume_id: Optional[UUID] = None
    application_status: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
