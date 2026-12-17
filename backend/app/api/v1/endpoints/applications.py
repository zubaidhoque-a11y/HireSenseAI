from typing import Annotated, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_recruiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationResponse, ApplicationUpdate
from app.services.application import (
    create_application,
    delete_application,
    get_application_by_id,
    get_applications,
    update_application,
)

router = APIRouter()


@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a job application",
)
def create_application_endpoint(
    application_in: ApplicationCreate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationResponse:
    return create_application(db, application_in, current_user)


@router.get(
    "/",
    response_model=List[ApplicationResponse],
    summary="List applications",
)
def list_applications_endpoint(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
    job_id: Optional[UUID] = Query(default=None, description="Filter by job ID"),
) -> List[ApplicationResponse]:
    return get_applications(
        db, current_user, skip=skip, limit=limit, job_id=job_id
    )


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
    summary="Get an application by ID",
)
def get_application_endpoint(
    application_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationResponse:
    return get_application_by_id(db, application_id, current_user)


@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse,
    summary="Update an application by ID",
)
def update_application_endpoint(
    application_id: UUID,
    application_in: ApplicationUpdate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationResponse:
    return update_application(db, application_id, application_in, current_user)


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an application by ID",
)
def delete_application_endpoint(
    application_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_application(db, application_id, current_user)
