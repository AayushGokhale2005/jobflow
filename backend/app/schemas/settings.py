
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

class SettingsRead(BaseModel):
    id: UUID
    user_id: UUID
    has_ollama_api_key: bool = False
    default_ai_model: str
    resume_template: str
    cover_letter_template: str
    email_sync_frequency_minutes: int
    notify_new_matching_jobs: bool
    notify_interview_invitations: bool
    notify_assessment_deadlines: bool
    notify_application_reminders: bool
    notify_daily_summary: bool
    dark_mode: bool
    timezone: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class SettingsUpdate(BaseModel):
    ollama_api_key: Optional[str] = None
    default_ai_model: Optional[str] = None
    resume_template: Optional[str] = None
    cover_letter_template: Optional[str] = None
    email_sync_frequency_minutes: Optional[int] = Field(None, ge=5, le=1440)
    notify_new_matching_jobs: Optional[bool] = None
    notify_interview_invitations: Optional[bool] = None
    notify_assessment_deadlines: Optional[bool] = None
    notify_application_reminders: Optional[bool] = None
    notify_daily_summary: Optional[bool] = None
    dark_mode: Optional[bool] = None
    timezone: Optional[str] = None
