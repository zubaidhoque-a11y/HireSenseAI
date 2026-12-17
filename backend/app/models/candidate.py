import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    recruiter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    total_experience: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    education: Mapped[List[dict]] = mapped_column(JSONB, nullable=False, default=list)
    skills: Mapped[List[str]] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=True,
    )

    resumes: Mapped[List["Resume"]] = relationship(  # noqa: F821
        "Resume", back_populates="candidate", cascade="all, delete-orphan"
    )
    applications: Mapped[List["Application"]] = relationship(  # noqa: F821
        "Application", back_populates="candidate", cascade="all, delete-orphan"
    )
    recruiter: Mapped["User"] = relationship("User", back_populates="candidates")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Candidate(id={self.id}, full_name={self.full_name}, email={self.email})>"
