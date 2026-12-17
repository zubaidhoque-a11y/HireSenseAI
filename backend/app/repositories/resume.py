from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.repositories.base import BaseRepository


class ResumeRepository(BaseRepository[Resume]):
    def __init__(self, db: Session):
        super().__init__(Resume, db)

    def get_by_id(self, resume_id: UUID) -> Optional[Resume]:
        return (
            self.db.query(Resume)
            .filter(Resume.id == resume_id)
            .first()
        )

    def get_by_candidate(
        self, candidate_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Resume]:
        return (
            self.db.query(Resume)
            .filter(Resume.candidate_id == candidate_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_multi(
        self, skip: int = 0, limit: int = 100
    ) -> List[Resume]:
        return self.db.query(Resume).offset(skip).limit(limit).all()

    def update_status(
        self, resume: Resume, status: str
    ) -> Resume:
        resume.processing_status = status
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def update_extracted_data(
        self,
        resume: Resume,
        extracted_text: Optional[str],
        extracted_full_name: Optional[str],
        extracted_email: Optional[str],
        extracted_phone: Optional[str],
        extracted_skills: List[str],
        extracted_education: List[dict],
        extracted_experience: List[dict],
        extracted_years_of_experience: Optional[int],
        processing_status: str,
    ) -> Resume:
        resume.extracted_text = extracted_text
        resume.extracted_full_name = extracted_full_name
        resume.extracted_email = extracted_email
        resume.extracted_phone = extracted_phone
        resume.extracted_skills = extracted_skills
        resume.extracted_education = extracted_education
        resume.extracted_experience = extracted_experience
        resume.extracted_years_of_experience = extracted_years_of_experience
        resume.processing_status = processing_status
        self.db.commit()
        self.db.refresh(resume)
        return resume
