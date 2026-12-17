from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.application import ApplicationRepository
from app.repositories.job import JobRepository
from app.schemas.application import ApplicationCreate, ApplicationResponse, ApplicationUpdate


def create_application(
    db: Session, application_in: ApplicationCreate, recruiter: User
) -> ApplicationResponse:
    job_repo = JobRepository(db)
    job = job_repo.get(application_in.job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    if job.recruiter_id != recruiter.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create applications for this job",
        )
    app_repo = ApplicationRepository(db)
    existing = app_repo.get_by_job_and_candidate(
        application_in.job_id, application_in.candidate_id
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Application already exists for this job and candidate",
        )
    app_data = {
        "job_id": application_in.job_id,
        "candidate_id": application_in.candidate_id,
        "resume_id": application_in.resume_id,
        "application_status": application_in.application_status or "PENDING",
    }
    application = app_repo.create(app_data)
    return ApplicationResponse.model_validate(application)


def get_applications(
    db: Session,
    recruiter: User,
    skip: int = 0,
    limit: int = 100,
    job_id: Optional[UUID] = None,
) -> List[ApplicationResponse]:
    app_repo = ApplicationRepository(db)
    if job_id:
        job_repo = JobRepository(db)
        job = job_repo.get(str(job_id))
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job not found",
            )
        if job.recruiter_id != recruiter.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view applications for this job",
            )
        applications = app_repo.get_by_job(job_id, skip=skip, limit=limit)
    else:
        applications = app_repo.get_multi(skip=skip, limit=limit)
    return [ApplicationResponse.model_validate(a) for a in applications]


def get_application_by_id(
    db: Session, application_id: UUID, recruiter: User
) -> ApplicationResponse:
    app_repo = ApplicationRepository(db)
    application = app_repo.get(str(application_id))
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    job_repo = JobRepository(db)
    job = job_repo.get(str(application.job_id))
    if not job or job.recruiter_id != recruiter.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this application",
        )
    return ApplicationResponse.model_validate(application)


def update_application(
    db: Session,
    application_id: UUID,
    application_in: ApplicationUpdate,
    recruiter: User,
) -> ApplicationResponse:
    app_repo = ApplicationRepository(db)
    application = app_repo.get(str(application_id))
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    job_repo = JobRepository(db)
    job = job_repo.get(str(application.job_id))
    if not job or job.recruiter_id != recruiter.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this application",
        )
    update_data = application_in.model_dump(exclude_unset=True)
    updated = app_repo.update(application, update_data)
    return ApplicationResponse.model_validate(updated)


def delete_application(
    db: Session, application_id: UUID, recruiter: User
) -> bool:
    app_repo = ApplicationRepository(db)
    application = app_repo.get(str(application_id))
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    job_repo = JobRepository(db)
    job = job_repo.get(str(application.job_id))
    if not job or job.recruiter_id != recruiter.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this application",
        )
    return app_repo.delete(str(application_id))
