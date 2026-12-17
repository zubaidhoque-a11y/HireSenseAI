from typing import Annotated, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_recruiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.job import JobCreate, JobResponse, JobUpdate
from app.services.job import (
    create_job,
    delete_job,
    get_job_by_id,
    get_jobs,
    update_job,
)

router = APIRouter()


@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a job",
)
def create_job_endpoint(
    job_in: JobCreate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> JobResponse:
    return create_job(db, job_in, current_user)


@router.get(
    "/",
    response_model=List[JobResponse],
    summary="List jobs for the current recruiter",
)
def list_jobs_endpoint(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = Query(
        default=None, pattern="^(DRAFT|ACTIVE|CLOSED)$", description="Filter by job status"
    ),
) -> List[JobResponse]:
    return get_jobs(db, current_user, skip=skip, limit=limit, status=status)


@router.get(
    "/{job_id}",
    response_model=JobResponse,
    summary="Get a job by ID",
)
def get_job_endpoint(
    job_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> JobResponse:
    return get_job_by_id(db, job_id, current_user)


@router.patch(
    "/{job_id}",
    response_model=JobResponse,
    summary="Update a job by ID",
)
def update_job_endpoint(
    job_id: UUID,
    job_in: JobUpdate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> JobResponse:
    return update_job(db, job_id, job_in, current_user)


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a job by ID",
)
def delete_job_endpoint(
    job_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_job(db, job_id, current_user)
