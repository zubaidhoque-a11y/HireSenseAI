from typing import List
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.candidate import CandidateRepository
from app.schemas.candidate import CandidateCreate, CandidateResponse, CandidateUpdate


def create_candidate(
    db: Session, candidate_in: CandidateCreate, recruiter: User
) -> CandidateResponse:
    repo = CandidateRepository(db)
    existing = repo.get_by_email_and_recruiter(candidate_in.email, recruiter.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Candidate with this email already exists",
        )
    candidate_data = {
        "recruiter_id": recruiter.id,
        "full_name": candidate_in.full_name,
        "email": candidate_in.email,
        "phone": candidate_in.phone,
        "location": candidate_in.location,
        "total_experience": candidate_in.total_experience,
        "education": candidate_in.education,
        "skills": candidate_in.skills,
    }
    candidate = repo.create(candidate_data)
    return CandidateResponse.model_validate(candidate)


def get_candidates(
    db: Session, recruiter: User, skip: int = 0, limit: int = 100
) -> List[CandidateResponse]:
    repo = CandidateRepository(db)
    candidates = repo.get_multi_by_recruiter(
        recruiter.id, skip=skip, limit=limit
    )
    return [CandidateResponse.model_validate(c) for c in candidates]


def get_candidate_by_id(
    db: Session, candidate_id: UUID, recruiter: User
) -> CandidateResponse:
    repo = CandidateRepository(db)
    candidate = repo.get_by_id_and_recruiter(candidate_id, recruiter.id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found",
        )
    return CandidateResponse.model_validate(candidate)


def update_candidate(
    db: Session,
    candidate_id: UUID,
    candidate_in: CandidateUpdate,
    recruiter: User,
) -> CandidateResponse:
    repo = CandidateRepository(db)
    candidate = repo.get_by_id_and_recruiter(candidate_id, recruiter.id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found",
        )
    update_data = candidate_in.model_dump(exclude_unset=True)
    if "email" in update_data:
        existing = repo.get_by_email_and_recruiter(update_data["email"], recruiter.id)
        if existing and existing.id != candidate_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Candidate with this email already exists",
            )
    updated = repo.update(candidate, update_data)
    return CandidateResponse.model_validate(updated)


def delete_candidate(db: Session, candidate_id: UUID, recruiter: User) -> bool:
    repo = CandidateRepository(db)
    candidate = repo.get_by_id_and_recruiter(candidate_id, recruiter.id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found",
        )
    return repo.delete(str(candidate_id))
