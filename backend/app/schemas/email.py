
from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel

class EmailRead(BaseModel):
    id: UUID
    user_id: UUID
    application_id: Optional[UUID] = None
    gmail_message_id: str
    gmail_thread_id: Optional[str] = None
    subject: str
    sender: str
    recipients: List[str] = []
    snippet: Optional[str] = None
    body_text: Optional[str] = None
    body_html: Optional[str] = None
    category: str
    classification_confidence: Optional[float] = None
    received_at: datetime
    is_read: bool
    labels: List[str] = []
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class EmailUpdate(BaseModel):
    is_read: Optional[bool] = None
    category: Optional[str] = None
    application_id: Optional[UUID] = None

class SyncResult(BaseModel):
    status: str
    synced: int
