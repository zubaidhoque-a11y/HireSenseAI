from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.job_analysis import JobAnalysis
from app.models.match_result import MatchResult
from app.repositories.base import BaseRepository


class JobAnalysisRepository(BaseRepository[JobAnalysis]):
    def __init__(self, db: Session):
        super().__init__(JobAnalysis, db)

    def get_by_id(self, analysis_id: UUID) -> Optional[JobAnalysis]:
        return (
            self.db.query(JobAnalysis)
            .filter(JobAnalysis.id == analysis_id)
            .first()
        )

    def get_by_job(self, job_id: UUID) -> Optional[JobAnalysis]:
        return (
            self.db.query(JobAnalysis)
            .filter(JobAnalysis.job_id == job_id)
            .first()
        )

    def create_or_update(
        self,
        job_id: UUID,
        analysis_data: dict,
    ) -> JobAnalysis:
        existing = self.get_by_job(job_id)
        if existing:
            for field, value in analysis_data.items():
                setattr(existing, field, value)
            self.db.commit()
            self.db.refresh(existing)
            return existing
        analysis_data["job_id"] = job_id
        analysis = self.create(analysis_data)
        return analysis


class MatchResultRepository(BaseRepository[MatchResult]):
    def __init__(self, db: Session):
        super().__init__(MatchResult, db)

    def get_by_id(self, match_id: UUID) -> Optional[MatchResult]:
        return (
            self.db.query(MatchResult)
            .filter(MatchResult.id == match_id)
            .first()
        )

    def get_by_job_and_candidate(
        self, job_id: UUID, candidate_id: UUID
    ) -> Optional[MatchResult]:
        return (
            self.db.query(MatchResult)
            .filter(MatchResult.job_id == job_id)
            .filter(MatchResult.candidate_id == candidate_id)
            .first()
        )

    def get_multi_by_job(
        self, job_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[MatchResult]:
        return (
            self.db.query(MatchResult)
            .filter(MatchResult.job_id == job_id)
            .order_by(MatchResult.overall_score.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi_by_candidate(
        self, candidate_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[MatchResult]:
        return (
            self.db.query(MatchResult)
            .filter(MatchResult.candidate_id == candidate_id)
            .order_by(MatchResult.overall_score.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create_or_update(
        self,
        job_id: UUID,
        candidate_id: UUID,
        match_data: dict,
    ) -> MatchResult:
        existing = self.get_by_job_and_candidate(job_id, candidate_id)
        if existing:
            for field, value in match_data.items():
                setattr(existing, field, value)
            self.db.commit()
            self.db.refresh(existing)
            return existing
        match_data["job_id"] = job_id
        match_data["candidate_id"] = candidate_id
        match = self.create(match_data)
        return match
