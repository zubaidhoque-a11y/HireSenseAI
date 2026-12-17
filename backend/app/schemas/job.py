from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    company_id: UUID
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    location: Optional[str] = Field(default=None, max_length=255)
    employment_type: Optional[str] = Field(default=None, max_length=50)
    experience_level: Optional[str] = Field(default=None, max_length=50)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    minimum_experience: Optional[int] = Field(default=None, ge=0)
    maximum_experience: Optional[int] = Field(default=None, ge=0)
    status: Optional[str] = Field(default="DRAFT", pattern="^(DRAFT|ACTIVE|CLOSED)$")


class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, min_length=1)
    location: Optional[str] = Field(default=None, max_length=255)
    employment_type: Optional[str] = Field(default=None, max_length=50)
    experience_level: Optional[str] = Field(default=None, max_length=50)
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    minimum_experience: Optional[int] = Field(default=None, ge=0)
    maximum_experience: Optional[int] = Field(default=None, ge=0)
    status: Optional[str] = Field(default=None, pattern="^(DRAFT|ACTIVE|CLOSED)$")


class JobResponse(BaseModel):
    id: UUID
    company_id: UUID
    recruiter_id: UUID
    title: str
    description: str
    location: Optional[str] = None
    employment_type: Optional[str] = None
    experience_level: Optional[str] = None
    required_skills: List[str]
    preferred_skills: List[str]
    minimum_experience: Optional[int] = None
    maximum_experience: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
