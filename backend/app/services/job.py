from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.company import CompanyRepository
from app.repositories.job import JobRepository
from app.schemas.job import JobCreate, JobResponse, JobUpdate


def create_job(
    db: Session, job_in: JobCreate, recruiter: User
) -> JobResponse:
    company_repo = CompanyRepository(db)
    company = company_repo.get_by_id_and_recruiter(job_in.company_id, recruiter.id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found or you do not have access to it",
        )

    if (
        job_in.minimum_experience is not None
        and job_in.maximum_experience is not None
        and job_in.minimum_experience > job_in.maximum_experience
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimum experience cannot exceed maximum experience",
        )

    repo = JobRepository(db)
    job_data = {
        "company_id": job_in.company_id,
        "recruiter_id": recruiter.id,
        "title": job_in.title,
        "description": job_in.description,
        "location": job_in.location,
        "employment_type": job_in.employment_type,
        "experience_level": job_in.experience_level,
        "required_skills": job_in.required_skills,
        "preferred_skills": job_in.preferred_skills,
        "minimum_experience": job_in.minimum_experience,
        "maximum_experience": job_in.maximum_experience,
        "status": job_in.status,
    }
    job = repo.create(job_data)
    return JobResponse.model_validate(job)


def get_jobs(
    db: Session,
    recruiter: User,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
) -> List[JobResponse]:
    repo = JobRepository(db)
    jobs = repo.get_by_recruiter(recruiter.id, skip=skip, limit=limit)
    if status:
        jobs = [j for j in jobs if j.status == status]
    return [JobResponse.model_validate(j) for j in jobs]


def get_job_by_id(
    db: Session, job_id: UUID, recruiter: User
) -> JobResponse:
    repo = JobRepository(db)
    job = repo.get_by_id_and_recruiter(job_id, recruiter.id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    return JobResponse.model_validate(job)


def update_job(
    db: Session,
    job_id: UUID,
    job_in: JobUpdate,
    recruiter: User,
) -> JobResponse:
    repo = JobRepository(db)
    job = repo.get_by_id_and_recruiter(job_id, recruiter.id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    update_data = job_in.model_dump(exclude_unset=True)
    updated = repo.update(job, update_data)
    return JobResponse.model_validate(updated)


def delete_job(db: Session, job_id: UUID, recruiter: User) -> bool:
    repo = JobRepository(db)
    job = repo.get_by_id_and_recruiter(job_id, recruiter.id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    return repo.delete(str(job_id))
