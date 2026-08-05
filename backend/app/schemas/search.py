
from typing import Any, Dict, List, Optional
from pydantic import BaseModel

class SearchResultItem(BaseModel):
    id: str
    type: str
    title: str
    subtitle: Optional[str] = None
    snippet: Optional[str] = None
    score: float = 0
    link: str
    metadata: Dict[str, Any] = {}

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]
    total: int
