from typing import List, Optional
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.job import Job
from app.repositories.base import BaseRepository


class CompanyRepository(BaseRepository[Company]):
    def __init__(self, db: Session):
        super().__init__(Company, db)

    def get_by_recruiter(
        self, recruiter_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Company]:
        return (
            self.db.query(Company)
            .filter(Company.recruiter_id == recruiter_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_id_and_recruiter(
        self, company_id: UUID, recruiter_id: UUID
    ) -> Optional[Company]:
        return (
            self.db.query(Company)
            .filter(Company.id == company_id, Company.recruiter_id == recruiter_id)
            .first()
        )

    def get_job_counts(self, company_id: UUID) -> dict:
        """Return job counts by status for a company."""
        total = (
            self.db.query(func.count(Job.id))
            .filter(Job.company_id == company_id)
            .scalar()
        )
        active = (
            self.db.query(func.count(Job.id))
            .filter(Job.company_id == company_id, Job.status == "ACTIVE")
            .scalar()
        )
        draft = (
            self.db.query(func.count(Job.id))
            .filter(Job.company_id == company_id, Job.status == "DRAFT")
            .scalar()
        )
        closed = (
            self.db.query(func.count(Job.id))
            .filter(Job.company_id == company_id, Job.status == "CLOSED")
            .scalar()
        )
        return {
            "total_jobs": total or 0,
            "active_jobs": active or 0,
            "draft_jobs": draft or 0,
            "closed_jobs": closed or 0,
        }
