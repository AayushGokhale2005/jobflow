
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, Field

class ResumeRead(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    original_filename: str
    content_type: str
    file_size_bytes: int
    is_default: bool
    parsed_data: Dict[str, Any] = {}
    raw_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class ResumeUpdate(BaseModel):
    title: Optional[str] = None
    is_default: Optional[bool] = None
