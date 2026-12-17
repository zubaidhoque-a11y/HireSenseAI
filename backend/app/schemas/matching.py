from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ScoreBreakdown(BaseModel):
    skills_score: float = Field(default=0.0, ge=0, le=100)
    experience_score: float = Field(default=0.0, ge=0, le=100)
    education_score: float = Field(default=0.0, ge=0, le=100)
    explanation: Optional[str] = None


class JobAnalysisResponse(BaseModel):
    id: UUID
    job_id: UUID
    analysis_version: str
    raw_description: Optional[str] = None
    extracted_required_skills: List[str] = []
    extracted_preferred_skills: List[str] = []
    extracted_experience_level: Optional[str] = None
    extracted_minimum_experience: Optional[int] = None
    extracted_maximum_experience: Optional[int] = None
    extracted_key_responsibilities: List[str] = []
    extracted_qualifications: List[str] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class MatchResultResponse(BaseModel):
    id: UUID
    job_id: UUID
    candidate_id: UUID
    overall_score: float = Field(ge=0, le=100)
    skills_score: float = Field(default=0.0, ge=0, le=100)
    experience_score: float = Field(default=0.0, ge=0, le=100)
    education_score: float = Field(default=0.0, ge=0, le=100)
    explanation: Optional[str] = None
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    candidate_skills: List[str] = []
    job_required_skills: List[str] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class MatchSummary(BaseModel):
    id: UUID
    job_id: UUID
    candidate_id: UUID
    overall_score: float = Field(ge=0, le=100)
    skills_score: float = Field(default=0.0, ge=0, le=100)
    experience_score: float = Field(default=0.0, ge=0, le=100)
    education_score: float = Field(default=0.0, ge=0, le=100)
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class MatchRequest(BaseModel):
    candidate_ids: Optional[List[UUID]] = None
    limit: int = Field(default=50, ge=1, le=200)


class MatchResponse(BaseModel):
    job_id: UUID
    matches: List[MatchResultResponse]
    total: int
