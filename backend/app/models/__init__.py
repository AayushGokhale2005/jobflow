"""SQLAlchemy ORM models for JobFlow."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, TSVECTOR, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.enums import (
    ApplicationStatus,
    ATSProvider,
    EmailCategory,
    NotificationType,
    OAuthProvider,
    Role,
    WorkMode,
)


def _uuid() -> uuid.UUID:
    return uuid.uuid4()


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    avatar_url: Mapped[Optional[str]] = mapped_column(String(1024))
    role: Mapped[str] = mapped_column(String(50), default=Role.USER.value, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    hashed_password: Mapped[Optional[str]] = mapped_column(String(255))
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    oauth_accounts: Mapped[list[OAuthAccount]] = relationship(back_populates="user", cascade="all, delete-orphan")
    profile: Mapped[Optional[Profile]] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    resumes: Mapped[list[Resume]] = relationship(back_populates="user", cascade="all, delete-orphan")
    applications: Mapped[list[Application]] = relationship(back_populates="user", cascade="all, delete-orphan")
    cover_letters: Mapped[list[CoverLetter]] = relationship(back_populates="user", cascade="all, delete-orphan")
    emails: Mapped[list[EmailMessage]] = relationship(back_populates="user", cascade="all, delete-orphan")
    notifications: Mapped[list[Notification]] = relationship(back_populates="user", cascade="all, delete-orphan")
    settings: Mapped[Optional[UserSettings]] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    gmail_credentials: Mapped[Optional[GmailCredential]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class OAuthAccount(Base, TimestampMixin):
    __tablename__ = "oauth_accounts"
    __table_args__ = (UniqueConstraint("provider", "provider_user_id", name="uq_oauth_provider_user"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)  # OAuthProvider
    provider_user_id: Mapped[str] = mapped_column(String(255), nullable=False)
    access_token_encrypted: Mapped[Optional[str]] = mapped_column(Text)
    refresh_token_encrypted: Mapped[Optional[str]] = mapped_column(Text)
    token_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    scopes: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), default=list)

    user: Mapped[User] = relationship(back_populates="oauth_accounts")


class Profile(Base, TimestampMixin):
    __tablename__ = "profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    preferred_role: Mapped[Optional[str]] = mapped_column(String(255))
    preferred_countries: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    preferred_cities: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    work_modes: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)  # WorkMode values
    expected_salary_min: Mapped[Optional[int]] = mapped_column(Integer)
    expected_salary_max: Mapped[Optional[int]] = mapped_column(Integer)
    salary_currency: Mapped[str] = mapped_column(String(8), default="USD")
    years_of_experience: Mapped[Optional[float]] = mapped_column(Float)
    visa_sponsorship_required: Mapped[bool] = mapped_column(Boolean, default=False)
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(512))
    github_url: Mapped[Optional[str]] = mapped_column(String(512))
    portfolio_url: Mapped[Optional[str]] = mapped_column(String(512))
    default_resume_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="SET NULL", use_alter=True, name="fk_profiles_default_resume"),
        nullable=True,
    )
    bio: Mapped[Optional[str]] = mapped_column(Text)
    skills: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)

    user: Mapped[User] = relationship(back_populates="profile")


class Resume(Base, TimestampMixin):
    __tablename__ = "resumes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(512), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    content_type: Mapped[str] = mapped_column(String(128), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    parsed_data: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    raw_text: Mapped[Optional[str]] = mapped_column(Text)
    search_vector: Mapped[Optional[Any]] = mapped_column(TSVECTOR)

    user: Mapped[User] = relationship(back_populates="resumes")
    versions: Mapped[list[ResumeVersion]] = relationship(back_populates="resume", cascade="all, delete-orphan")


class ResumeVersion(Base, TimestampMixin):
    __tablename__ = "resume_versions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    resume_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    label: Mapped[Optional[str]] = mapped_column(String(255))
    storage_key: Mapped[str] = mapped_column(String(1024), nullable=False)
    parsed_data: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    change_notes: Mapped[Optional[str]] = mapped_column(Text)

    resume: Mapped[Resume] = relationship(back_populates="versions")


class Company(Base, TimestampMixin):
    __tablename__ = "companies"
    __table_args__ = (UniqueConstraint("slug", name="uq_company_slug"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    website: Mapped[Optional[str]] = mapped_column(String(512))
    careers_url: Mapped[Optional[str]] = mapped_column(String(1024))
    ats_provider: Mapped[Optional[str]] = mapped_column(String(50))  # ATSProvider
    ats_board_token: Mapped[Optional[str]] = mapped_column(String(255))
    logo_url: Mapped[Optional[str]] = mapped_column(String(1024))
    description: Mapped[Optional[str]] = mapped_column(Text)
    headquarters_country: Mapped[Optional[str]] = mapped_column(String(100))
    headquarters_city: Mapped[Optional[str]] = mapped_column(String(100))
    search_vector: Mapped[Optional[Any]] = mapped_column(TSVECTOR)

    jobs: Mapped[list[Job]] = relationship(back_populates="company", cascade="all, delete-orphan")


class Job(Base, TimestampMixin):
    __tablename__ = "jobs"
    __table_args__ = (
        UniqueConstraint("external_id", "ats_provider", name="uq_job_external_ats"),
        Index("ix_jobs_posted_at", "posted_at"),
        Index("ix_jobs_country", "country"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    external_id: Mapped[str] = mapped_column(String(255), nullable=False)
    ats_provider: Mapped[str] = mapped_column(String(50), default=ATSProvider.CUSTOM.value)
    title: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    description_html: Mapped[Optional[str]] = mapped_column(Text)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(512))
    country: Mapped[Optional[str]] = mapped_column(String(100))
    city: Mapped[Optional[str]] = mapped_column(String(100))
    work_mode: Mapped[Optional[str]] = mapped_column(String(50))  # WorkMode
    salary_min: Mapped[Optional[int]] = mapped_column(Integer)
    salary_max: Mapped[Optional[int]] = mapped_column(Integer)
    salary_currency: Mapped[Optional[str]] = mapped_column(String(8))
    technologies: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    required_skills: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    years_experience_min: Mapped[Optional[float]] = mapped_column(Float)
    visa_sponsorship: Mapped[Optional[bool]] = mapped_column(Boolean)
    posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    raw_payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    search_vector: Mapped[Optional[Any]] = mapped_column(TSVECTOR)

    company: Mapped[Company] = relationship(back_populates="jobs")
    matches: Mapped[list[JobMatch]] = relationship(back_populates="job", cascade="all, delete-orphan")
    applications: Mapped[list[Application]] = relationship(back_populates="job")


class JobMatch(Base, TimestampMixin):
    __tablename__ = "job_matches"
    __table_args__ = (UniqueConstraint("user_id", "job_id", name="uq_user_job_match"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    explanation: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    factors: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)

    job: Mapped[Job] = relationship(back_populates="matches")


class Application(Base, TimestampMixin):
    __tablename__ = "applications"
    __table_args__ = (
        Index("ix_applications_status", "status"),
        Index("ix_applications_applied_at", "applied_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True
    )
    company_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(512), nullable=False)
    country: Mapped[Optional[str]] = mapped_column(String(100))
    applied_at: Mapped[Optional[date]] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(50), default=ApplicationStatus.PENDING.value, nullable=False)
    resume_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL")
    )
    resume_version_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("resume_versions.id", ondelete="SET NULL")
    )
    cover_letter_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cover_letters.id", ondelete="SET NULL", use_alter=True, name="fk_applications_cover_letter"),
    )
    job_url: Mapped[Optional[str]] = mapped_column(String(2048))
    recruiter_name: Mapped[Optional[str]] = mapped_column(String(255))
    recruiter_email: Mapped[Optional[str]] = mapped_column(String(320))
    notes: Mapped[Optional[str]] = mapped_column(Text)
    match_score: Mapped[Optional[float]] = mapped_column(Float)
    search_vector: Mapped[Optional[Any]] = mapped_column(TSVECTOR)

    user: Mapped[User] = relationship(back_populates="applications")
    job: Mapped[Optional[Job]] = relationship(back_populates="applications")
    timeline: Mapped[list[ApplicationTimeline]] = relationship(
        back_populates="application", cascade="all, delete-orphan", order_by="ApplicationTimeline.created_at"
    )


class ApplicationTimeline(Base, TimestampMixin):
    __tablename__ = "application_timeline"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    application_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False
    )
    from_status: Mapped[Optional[str]] = mapped_column(String(50))
    to_status: Mapped[str] = mapped_column(String(50), nullable=False)
    note: Mapped[Optional[str]] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(50), default="manual")  # manual | email | system

    application: Mapped[Application] = relationship(back_populates="timeline")


class CoverLetter(Base, TimestampMixin):
    __tablename__ = "cover_letters"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    application_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("applications.id", ondelete="SET NULL", use_alter=True, name="fk_cover_letters_application_id")
    )
    company: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(512), nullable=False)
    markdown_content: Mapped[str] = mapped_column(Text, nullable=False)
    html_content: Mapped[Optional[str]] = mapped_column(Text)
    pdf_storage_key: Mapped[Optional[str]] = mapped_column(String(1024))
    model_used: Mapped[Optional[str]] = mapped_column(String(100))
    prompt_version: Mapped[str] = mapped_column(String(50), default="v1")
    status: Mapped[str] = mapped_column(String(50), default="completed")  # pending | completed | failed
    search_vector: Mapped[Optional[Any]] = mapped_column(TSVECTOR)

    user: Mapped[User] = relationship(back_populates="cover_letters")


class GmailCredential(Base, TimestampMixin):
    __tablename__ = "gmail_credentials"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    email_address: Mapped[str] = mapped_column(String(320), nullable=False)
    access_token_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    refresh_token_encrypted: Mapped[Optional[str]] = mapped_column(Text)
    token_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    scopes: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    history_id: Mapped[Optional[str]] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    user: Mapped[User] = relationship(back_populates="gmail_credentials")


class EmailMessage(Base, TimestampMixin):
    __tablename__ = "emails"
    __table_args__ = (
        UniqueConstraint("user_id", "gmail_message_id", name="uq_user_gmail_message"),
        Index("ix_emails_category", "category"),
        Index("ix_emails_received_at", "received_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    application_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("applications.id", ondelete="SET NULL")
    )
    gmail_message_id: Mapped[str] = mapped_column(String(255), nullable=False)
    gmail_thread_id: Mapped[Optional[str]] = mapped_column(String(255))
    subject: Mapped[str] = mapped_column(String(1024), nullable=False)
    sender: Mapped[str] = mapped_column(String(512), nullable=False)
    recipients: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    snippet: Mapped[Optional[str]] = mapped_column(Text)
    body_text: Mapped[Optional[str]] = mapped_column(Text)
    body_html: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(50), default=EmailCategory.UNCLASSIFIED.value)
    classification_confidence: Mapped[Optional[float]] = mapped_column(Float)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    labels: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    search_vector: Mapped[Optional[Any]] = mapped_column(TSVECTOR)

    user: Mapped[User] = relationship(back_populates="emails")


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # NotificationType
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    link: Mapped[Optional[str]] = mapped_column(String(1024))
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict)

    user: Mapped[User] = relationship(back_populates="notifications")


class UserSettings(Base, TimestampMixin):
    __tablename__ = "settings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    ollama_api_key_encrypted: Mapped[Optional[str]] = mapped_column(Text)
    default_ai_model: Mapped[str] = mapped_column(String(100), default="llama3.1")
    resume_template: Mapped[str] = mapped_column(String(100), default="default")
    cover_letter_template: Mapped[str] = mapped_column(String(100), default="default")
    email_sync_frequency_minutes: Mapped[int] = mapped_column(Integer, default=15)
    notify_new_matching_jobs: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_interview_invitations: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_assessment_deadlines: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_application_reminders: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_daily_summary: Mapped[bool] = mapped_column(Boolean, default=True)
    dark_mode: Mapped[bool] = mapped_column(Boolean, default=True)
    timezone: Mapped[str] = mapped_column(String(64), default="UTC")

    user: Mapped[User] = relationship(back_populates="settings")


class AnalyticsSnapshot(Base, TimestampMixin):
    __tablename__ = "analytics"
    __table_args__ = (UniqueConstraint("user_id", "snapshot_date", name="uq_analytics_user_date"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
    metrics: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
