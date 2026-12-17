from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.job import Job
from app.repositories.base import BaseRepository


class JobRepository(BaseRepository[Job]):
    def __init__(self, db: Session):
        super().__init__(Job, db)

    def get_by_recruiter(
        self, recruiter_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Job]:
        return (
            self.db.query(Job)
            .filter(Job.recruiter_id == recruiter_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_company(
        self, company_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Job]:
        return (
            self.db.query(Job)
            .filter(Job.company_id == company_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_active(
        self, skip: int = 0, limit: int = 100
    ) -> List[Job]:
        return (
            self.db.query(Job)
            .filter(Job.status == "ACTIVE")
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_id_and_recruiter(
        self, job_id: UUID, recruiter_id: UUID
    ) -> Optional[Job]:
        return (
            self.db.query(Job)
            .filter(Job.id == job_id, Job.recruiter_id == recruiter_id)
            .first()
        )
