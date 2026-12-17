import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class JobAnalysis(Base):
    __tablename__ = "job_analyses"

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
        unique=True,
    )
    analysis_version: Mapped[str] = mapped_column(String(20), nullable=False, default="1.0")
    raw_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Normalized requirements extracted from the JD
    extracted_required_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    extracted_preferred_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    extracted_experience_level: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    extracted_minimum_experience: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    extracted_maximum_experience: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    extracted_key_responsibilities: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    extracted_qualifications: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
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

    __table_args__ = (
        UniqueConstraint("job_id", name="uq_job_analysis_job_id"),
    )

    def __repr__(self) -> str:
        return f"<JobAnalysis(id={self.id}, job_id={self.job_id})>"
