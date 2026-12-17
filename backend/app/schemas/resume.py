from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class ResumeUploadResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    original_filename: str
    file_type: str
    processing_status: str
    message: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class ResumeResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    original_filename: str
    file_type: str
    extracted_text: Optional[str] = None
    processing_status: str
    extracted_full_name: Optional[str] = None
    extracted_email: Optional[EmailStr] = None
    extracted_phone: Optional[str] = None
    extracted_skills: List[str] = []
    extracted_education: List[dict] = []
    extracted_experience: List[dict] = []
    extracted_years_of_experience: Optional[int] = None
    uploaded_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ResumeListResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    original_filename: str
    file_type: str
    processing_status: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class ResumeStatusResponse(BaseModel):
    id: UUID
    processing_status: str
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ExtractedCandidateInfo(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    skills: List[str] = Field(default_factory=list)
    education: List[dict] = Field(default_factory=list)
    experience: List[dict] = Field(default_factory=list)
    years_of_experience: Optional[int] = Field(default=None, ge=0)
