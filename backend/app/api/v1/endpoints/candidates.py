from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_recruiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.candidate import CandidateCreate, CandidateResponse, CandidateUpdate
from app.services.candidate import (
    create_candidate,
    delete_candidate,
    get_candidate_by_id,
    get_candidates,
    update_candidate,
)

router = APIRouter()


@router.post(
    "/",
    response_model=CandidateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a candidate",
)
def create_candidate_endpoint(
    candidate_in: CandidateCreate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> CandidateResponse:
    return create_candidate(db, candidate_in, current_user)


@router.get(
    "/",
    response_model=List[CandidateResponse],
    summary="List candidates for the current recruiter",
)
def list_candidates_endpoint(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> List[CandidateResponse]:
    return get_candidates(db, current_user, skip=skip, limit=limit)


@router.get(
    "/{candidate_id}",
    response_model=CandidateResponse,
    summary="Get a candidate by ID",
)
def get_candidate_endpoint(
    candidate_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CandidateResponse:
    return get_candidate_by_id(db, candidate_id, current_user)


@router.patch(
    "/{candidate_id}",
    response_model=CandidateResponse,
    summary="Update a candidate by ID",
)
def update_candidate_endpoint(
    candidate_id: UUID,
    candidate_in: CandidateUpdate,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> CandidateResponse:
    return update_candidate(db, candidate_id, candidate_in, current_user)


@router.delete(
    "/{candidate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a candidate by ID",
)
def delete_candidate_endpoint(
    candidate_id: UUID,
    current_user: Annotated[User, Depends(require_recruiter)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_candidate(db, candidate_id, current_user)
