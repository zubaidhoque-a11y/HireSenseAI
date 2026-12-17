from app.repositories.application import ApplicationRepository
from app.repositories.base import BaseRepository
from app.repositories.candidate import CandidateRepository
from app.repositories.company import CompanyRepository
from app.repositories.job import JobRepository
from app.repositories.resume import ResumeRepository
from app.repositories.user import UserRepository

__all__ = [
    "BaseRepository",
    "UserRepository",
    "CompanyRepository",
    "JobRepository",
    "CandidateRepository",
    "ResumeRepository",
    "ApplicationRepository",
]
