from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.repositories.base import BaseRepository


class CandidateRepository(BaseRepository[Candidate]):
    def __init__(self, db: Session):
        super().__init__(Candidate, db)

    def get_by_email(self, email: str) -> Optional[Candidate]:
        return self.db.query(Candidate).filter(Candidate.email == email).first()

    def get_by_email_and_recruiter(
        self, email: str, recruiter_id: UUID
    ) -> Optional[Candidate]:
        return (
            self.db.query(Candidate)
            .filter(Candidate.email == email, Candidate.recruiter_id == recruiter_id)
            .first()
        )

    def get_by_id(self, candidate_id: UUID) -> Optional[Candidate]:
        return self.db.query(Candidate).filter(Candidate.id == candidate_id).first()

    def get_by_id_and_recruiter(
        self, candidate_id: UUID, recruiter_id: UUID
    ) -> Optional[Candidate]:
        return (
            self.db.query(Candidate)
            .filter(Candidate.id == candidate_id, Candidate.recruiter_id == recruiter_id)
            .first()
        )

    def get_multi_by_recruiter(
        self, recruiter_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Candidate]:
        return (
            self.db.query(Candidate)
            .filter(Candidate.recruiter_id == recruiter_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
