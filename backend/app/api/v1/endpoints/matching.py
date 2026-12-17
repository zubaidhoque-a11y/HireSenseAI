from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.api.v1.deps import require_recruiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.matching import (
    JobAnalysisResponse,
    MatchRequest,
    MatchResponse,
    MatchResultResponse,
)
from app.services.matching import MatchingService

router = APIRouter()


@router.post(
    "/analyze-job/{job_id}",
    response_model=JobAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze a job description with AI",
)
def analyze_job_endpoint(
    job_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> JobAnalysisResponse:
    from app.repositories.job import JobRepository

    job_repo = JobRepository(db)
    job = job_repo.get_by_id_and_recruiter(job_id, current_user.id)
    if not job:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or access denied",
        )
    analysis = MatchingService().analyze_job(db, job_id)
    return analysis


@router.post(
    "/match/{job_id}",
    response_model=MatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Match candidates to a job",
)
def match_candidates_endpoint(
    job_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
    request: Optional[MatchRequest] = None,
) -> MatchResponse:
    from app.repositories.job import JobRepository

    job_repo = JobRepository(db)
    job = job_repo.get_by_id_and_recruiter(job_id, current_user.id)
    if not job:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or access denied",
        )

    candidate_ids = request.candidate_ids if request else None
    limit = request.limit if request else 50
    matches = MatchingService().match_candidates_to_job(
        db, job_id, candidate_ids=candidate_ids, limit=limit
    )
    return MatchResponse(
        job_id=job_id,
        matches=[MatchResultResponse.model_validate(m, from_attributes=True) for m in matches],
        total=len(matches),
    )


@router.get(
    "/matches/{job_id}",
    response_model=MatchResponse,
    status_code=status.HTTP_200_OK,
    summary="List ranked match results for a job",
)
def list_matches_endpoint(
    job_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> MatchResponse:
    from app.repositories.job import JobRepository
    from app.repositories.matching import MatchResultRepository

    job_repo = JobRepository(db)
    job = job_repo.get_by_id_and_recruiter(job_id, current_user.id)
    if not job:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or access denied",
        )

    repo = MatchResultRepository(db)
    matches = repo.get_multi_by_job(job_id, skip=skip, limit=limit)
    return MatchResponse(
        job_id=job_id,
        matches=[MatchResultResponse.model_validate(m, from_attributes=True) for m in matches],
        total=len(matches),
    )


@router.get(
    "/match/{match_id}",
    response_model=MatchResultResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a match result by ID",
)
def get_match_endpoint(
    match_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> MatchResultResponse:
    from app.repositories.matching import MatchResultRepository

    repo = MatchResultRepository(db)
    match = repo.get_by_id(match_id)
    if not match:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match result not found",
        )
    return MatchResultResponse.model_validate(match, from_attributes=True)
