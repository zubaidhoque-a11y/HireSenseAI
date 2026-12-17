from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_recruiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyResponse, CompanyUpdate
from app.schemas.job import JobResponse
from app.services.company import (
    create_company,
    delete_company,
    get_company_by_id,
    get_companies,
    get_company_jobs,
    update_company,
)

router = APIRouter()


@router.post(
    "/",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a company",
)
def create_company_endpoint(
    company_in: CompanyCreate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> CompanyResponse:
    return create_company(db, company_in, current_user)


@router.get(
    "/",
    response_model=List[CompanyResponse],
    summary="List companies for the current recruiter",
)
def list_companies_endpoint(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> List[CompanyResponse]:
    return get_companies(db, current_user, skip=skip, limit=limit)


@router.get(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Get a company by ID with job counts",
)
def get_company_endpoint(
    company_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CompanyResponse:
    return get_company_by_id(db, company_id, current_user)


@router.get(
    "/{company_id}/jobs",
    response_model=List[JobResponse],
    summary="List jobs for a company",
)
def list_company_jobs_endpoint(
    company_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
) -> List[JobResponse]:
    return get_company_jobs(db, company_id, current_user, skip=skip, limit=limit)


@router.patch(
    "/{company_id}",
    response_model=CompanyResponse,
    summary="Update a company by ID",
)
def update_company_endpoint(
    company_id: UUID,
    company_in: CompanyUpdate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> CompanyResponse:
    return update_company(db, company_id, company_in, current_user)


@router.delete(
    "/{company_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a company by ID",
)
def delete_company_endpoint(
    company_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_company(db, company_id, current_user)
