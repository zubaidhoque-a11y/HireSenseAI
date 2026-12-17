from typing import List
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.company import CompanyRepository
from app.repositories.job import JobRepository
from app.schemas.company import CompanyCreate, CompanyResponse, CompanyUpdate


def create_company(
    db: Session, company_in: CompanyCreate, recruiter: User
) -> CompanyResponse:
    repo = CompanyRepository(db)
    company_data = {
        "name": company_in.name,
        "description": company_in.description,
        "website": str(company_in.website) if company_in.website else None,
        "industry": company_in.industry,
        "email": str(company_in.email) if company_in.email else None,
        "phone": company_in.phone,
        "location": company_in.location,
        "recruiter_id": recruiter.id,
    }
    company = repo.create(company_data)
    return _build_response(repo, company)


def get_companies(
    db: Session, recruiter: User, skip: int = 0, limit: int = 100
) -> List[CompanyResponse]:
    repo = CompanyRepository(db)
    companies = repo.get_by_recruiter(recruiter.id, skip=skip, limit=limit)
    return [_build_response(repo, c) for c in companies]


def get_company_by_id(
    db: Session, company_id: UUID, recruiter: User
) -> CompanyResponse:
    repo = CompanyRepository(db)
    company = repo.get_by_id_and_recruiter(company_id, recruiter.id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )
    return _build_response(repo, company)


def update_company(
    db: Session,
    company_id: UUID,
    company_in: CompanyUpdate,
    recruiter: User,
) -> CompanyResponse:
    repo = CompanyRepository(db)
    company = repo.get_by_id_and_recruiter(company_id, recruiter.id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )
    update_data = company_in.model_dump(exclude_unset=True)
    if "website" in update_data and update_data["website"] is not None:
        update_data["website"] = str(update_data["website"])
    if "email" in update_data and update_data["email"] is not None:
        update_data["email"] = str(update_data["email"])
    updated = repo.update(company, update_data)
    return _build_response(repo, updated)


def delete_company(db: Session, company_id: UUID, recruiter: User) -> bool:
    repo = CompanyRepository(db)
    company = repo.get_by_id_and_recruiter(company_id, recruiter.id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    job_repo = JobRepository(db)
    dependent_jobs = job_repo.get_by_company(company_id)
    if dependent_jobs:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete company with existing jobs. Delete or reassign jobs first.",
        )

    return repo.delete(str(company_id))


def get_company_jobs(
    db: Session, company_id: UUID, recruiter: User, skip: int = 0, limit: int = 100
) -> List:
    """Get all jobs for a company, verifying recruiter ownership."""
    repo = CompanyRepository(db)
    company = repo.get_by_id_and_recruiter(company_id, recruiter.id)
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found",
        )

    job_repo = JobRepository(db)
    jobs = job_repo.get_by_company(company_id, skip=skip, limit=limit)
    return jobs


def _build_response(repo: CompanyRepository, company) -> CompanyResponse:
    job_counts = repo.get_job_counts(company.id)
    return CompanyResponse.model_validate(
        {
            **company.__dict__,
            **job_counts,
        }
    )
