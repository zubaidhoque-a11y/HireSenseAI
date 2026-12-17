from typing import Annotated, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, status, UploadFile
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_recruiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.resume import (
    ResumeListResponse,
    ResumeResponse,
    ResumeStatusResponse,
    ResumeUploadResponse,
)
from app.services.resume import (
    delete_resume,
    get_resume_by_id,
    get_resume_status,
    get_resumes,
    upload_resume,
)

router = APIRouter()


@router.post(
    "/upload",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a resume (PDF or DOCX)",
)
async def upload_resume_endpoint(
    file: Annotated[UploadFile, File(...)],
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
    candidate_id: Annotated[Optional[UUID], Form()] = None,
) -> ResumeUploadResponse:
    """
    Upload and process a resume file.

    - Accepts PDF and DOCX files (max 10 MB)
    - Requires recruiter authentication
    - Extracts text and candidate information
    - Creates candidate if candidate_id not provided and email can be extracted
    """
    result = upload_resume(db, file, candidate_id)
    return ResumeUploadResponse(**result)


@router.get(
    "/",
    response_model=List[ResumeListResponse],
    summary="List resumes",
)
def list_resumes_endpoint(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
) -> List[ResumeListResponse]:
    """List all resumes (authenticated users)."""
    resumes = get_resumes(db, skip=skip, limit=limit)
    return [ResumeListResponse.model_validate(r) for r in resumes]


@router.get(
    "/{resume_id}",
    response_model=ResumeResponse,
    summary="Get a resume by ID",
)
def get_resume_endpoint(
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ResumeResponse:
    """Get a resume by ID with extracted information."""
    resume = get_resume_by_id(db, resume_id)
    return ResumeResponse.model_validate(resume)


@router.get(
    "/{resume_id}/status",
    response_model=ResumeStatusResponse,
    summary="Get resume processing status",
)
def get_resume_status_endpoint(
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ResumeStatusResponse:
    """Get the processing status of a resume."""
    return get_resume_status(db, resume_id)


@router.delete(
    "/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a resume by ID",
)
def delete_resume_endpoint(
    resume_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Delete a resume and its associated file."""
    delete_resume(db, resume_id)
