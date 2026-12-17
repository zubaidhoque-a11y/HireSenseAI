import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Text, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class MatchResult(Base):
    __tablename__ = "match_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Explainable scoring (0-100)
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    skills_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    experience_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    education_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Skill match details
    matched_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    missing_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    # Snapshots for auditability/re-explainability
    candidate_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    job_required_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=True,
    )

    job: Mapped["Job"] = relationship("Job")  # noqa: F821
    candidate: Mapped["Candidate"] = relationship("Candidate")  # noqa: F821

    __table_args__ = (
        UniqueConstraint("job_id", "candidate_id", name="uq_match_result_job_candidate"),
    )

    def __repr__(self) -> str:
        return f"<MatchResult(id={self.id}, job_id={self.job_id}, candidate_id={self.candidate_id}, score={self.overall_score})>"
