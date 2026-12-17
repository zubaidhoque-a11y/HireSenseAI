from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class CandidateCreate(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=50)
    location: Optional[str] = Field(default=None, max_length=255)
    total_experience: Optional[int] = Field(default=None, ge=0)
    education: List[dict] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)


class CandidateUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    location: Optional[str] = Field(default=None, max_length=255)
    total_experience: Optional[int] = Field(default=None, ge=0)
    education: Optional[List[dict]] = None
    skills: Optional[List[str]] = None


class CandidateResponse(BaseModel):
    id: UUID
    recruiter_id: UUID
    full_name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    total_experience: Optional[int] = None
    education: List[dict]
    skills: List[str]
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
