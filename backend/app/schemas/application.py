
from datetime import date, datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field

class ApplicationTimelineRead(BaseModel):
    id: UUID
    application_id: UUID
    from_status: Optional[str] = None
    to_status: str
    note: Optional[str] = None
    source: str
    created_at: datetime
    model_config = {"from_attributes": True}

class ApplicationCreate(BaseModel):
    job_id: Optional[UUID] = None
    company_name: str
    role: str
    country: Optional[str] = None
    applied_at: Optional[date] = None
    status: str = "pending"
    resume_id: Optional[UUID] = None
    cover_letter_id: Optional[UUID] = None
    job_url: Optional[str] = None
    recruiter_name: Optional[str] = None
    recruiter_email: Optional[EmailStr] = None
    notes: Optional[str] = None

class ApplicationUpdate(BaseModel):
    company_name: Optional[str] = None
    role: Optional[str] = None
    country: Optional[str] = None
    applied_at: Optional[date] = None
    status: Optional[str] = None
    resume_id: Optional[UUID] = None
    cover_letter_id: Optional[UUID] = None
    job_url: Optional[str] = None
    recruiter_name: Optional[str] = None
    recruiter_email: Optional[EmailStr] = None
    notes: Optional[str] = None

class ApplicationRead(BaseModel):
    id: UUID
    user_id: UUID
    job_id: Optional[UUID] = None
    company_name: str
    role: str
    country: Optional[str] = None
    applied_at: Optional[date] = None
    status: str
    resume_id: Optional[UUID] = None
    resume_version_id: Optional[UUID] = None
    cover_letter_id: Optional[UUID] = None
    job_url: Optional[str] = None
    recruiter_name: Optional[str] = None
    recruiter_email: Optional[str] = None
    notes: Optional[str] = None
    match_score: Optional[float] = None
    timeline: List[ApplicationTimelineRead] = []
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
