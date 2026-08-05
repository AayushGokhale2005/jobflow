
from typing import Optional
from fastapi import APIRouter, Query
from app.core.deps import CurrentUser, DbSession
from app.schemas.search import SearchResponse
from app.services import search_service

router = APIRouter(prefix="/search", tags=["search"])

@router.get("", response_model=SearchResponse)
async def search(user: CurrentUser, db: DbSession, q: str = Query(..., min_length=1), types: Optional[str] = None):
    type_list = [t.strip() for t in types.split(",")] if types else None
    return await search_service.search(db, user.id, q, type_list)
