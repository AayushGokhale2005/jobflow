
from datetime import datetime
from typing import Literal, Optional
from uuid import UUID
from pydantic import BaseModel, Field

class CoverLetterGenerateRequest(BaseModel):
    company: str
    role: str
    job_id: Optional[UUID] = None
    application_id: Optional[UUID] = None
    resume_id: Optional[UUID] = None
    tone: Literal["professional", "enthusiastic", "concise"] = "professional"
    extra_notes: Optional[str] = None
    job_description: Optional[str] = None

class CoverLetterUpdate(BaseModel):
    markdown_content: str

class CoverLetterRead(BaseModel):
    id: UUID
    user_id: UUID
    application_id: Optional[UUID] = None
    company: str
    role: str
    markdown_content: str
    html_content: Optional[str] = None
    pdf_storage_key: Optional[str] = None
    model_used: Optional[str] = None
    prompt_version: str
    status: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
