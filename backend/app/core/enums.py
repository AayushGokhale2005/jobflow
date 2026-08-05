"""Shared enums used across models and schemas."""

from enum import Enum


class WorkMode(str, Enum):
    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"


class ApplicationStatus(str, Enum):
    DRAFT = "draft"
    PENDING = "pending"
    APPLIED = "applied"
    SCREENING = "screening"
    ONLINE_ASSESSMENT = "online_assessment"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"
    ACCEPTED = "accepted"


class EmailCategory(str, Enum):
    CONFIRMATION = "confirmation"
    INTERVIEW = "interview"
    ASSESSMENT = "assessment"
    REJECTION = "rejection"
    OFFER = "offer"
    OTHER = "other"
    UNCLASSIFIED = "unclassified"


class NotificationType(str, Enum):
    NEW_MATCHING_JOB = "new_matching_job"
    INTERVIEW_INVITATION = "interview_invitation"
    ASSESSMENT_DEADLINE = "assessment_deadline"
    APPLICATION_REMINDER = "application_reminder"
    DAILY_SUMMARY = "daily_summary"
    SYSTEM = "system"


class ATSProvider(str, Enum):
    GREENHOUSE = "greenhouse"
    LEVER = "lever"
    ASHBY = "ashby"
    SMARTRECRUITERS = "smartrecruiters"
    BAMBOOHR = "bamboohr"
    WORKABLE = "workable"
    CUSTOM = "custom"


class OAuthProvider(str, Enum):
    GOOGLE = "google"
    GITHUB = "github"


class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"
