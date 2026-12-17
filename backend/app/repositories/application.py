from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.application import Application
from app.repositories.base import BaseRepository


class ApplicationRepository(BaseRepository[Application]):
    def __init__(self, db: Session):
        super().__init__(Application, db)

    def get_by_job_and_candidate(
        self, job_id: UUID, candidate_id: UUID
    ) -> Optional[Application]:
        return (
            self.db.query(Application)
            .filter(
                Application.job_id == job_id,
                Application.candidate_id == candidate_id,
            )
            .first()
        )

    def get_by_job(
        self, job_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Application]:
        return (
            self.db.query(Application)
            .filter(Application.job_id == job_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_candidate(
        self, candidate_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Application]:
        return (
            self.db.query(Application)
            .filter(Application.candidate_id == candidate_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
