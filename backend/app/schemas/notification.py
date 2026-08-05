
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID
from pydantic import BaseModel, Field

class NotificationRead(BaseModel):
    id: UUID
    user_id: UUID
    type: str
    title: str
    body: str
    link: Optional[str] = None
    is_read: bool
    metadata: Dict[str, Any] = Field(default_factory=dict, validation_alias="metadata_json")
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True, "populate_by_name": True}
