"""Data access layer repositories."""

from app.repositories.analytics import AnalyticsRepository
from app.repositories.application import ApplicationRepository
from app.repositories.base import BaseRepository
from app.repositories.cover_letter import CoverLetterRepository
from app.repositories.email import EmailRepository, GmailCredentialRepository
from app.repositories.job import CompanyRepository, JobMatchRepository, JobRepository
from app.repositories.notification import NotificationRepository
from app.repositories.profile import ProfileRepository
from app.repositories.resume import ResumeRepository
from app.repositories.search import SearchRepository
from app.repositories.settings import SettingsRepository
from app.repositories.user import UserRepository

__all__ = [
    "AnalyticsRepository",
    "ApplicationRepository",
    "BaseRepository",
    "CompanyRepository",
    "CoverLetterRepository",
    "EmailRepository",
    "GmailCredentialRepository",
    "JobMatchRepository",
    "JobRepository",
    "NotificationRepository",
    "ProfileRepository",
    "ResumeRepository",
    "SearchRepository",
    "SettingsRepository",
    "UserRepository",
]
