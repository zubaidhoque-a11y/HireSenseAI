import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ResumeProcessingStatus(str):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False)
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    processing_status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=ResumeProcessingStatus.PENDING
    )
    # Extracted candidate information
    extracted_full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    extracted_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    extracted_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    extracted_skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    extracted_education: Mapped[List[dict]] = mapped_column(JSONB, nullable=False, default=list)
    extracted_experience: Mapped[List[dict]] = mapped_column(JSONB, nullable=False, default=list)
    extracted_years_of_experience: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=True,
    )

    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="resumes")  # noqa: F821
    applications: Mapped[List["Application"]] = relationship(  # noqa: F821
        "Application", back_populates="resume", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Resume(id={self.id}, filename={self.original_filename}, status={self.processing_status})>"
