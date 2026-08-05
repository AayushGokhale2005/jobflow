
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Query
from app.core.deps import CurrentUser, DbSession
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationUpdate
from app.services import application_service

router = APIRouter(prefix="/applications", tags=["applications"])

@router.get("", response_model=dict)
async def list_apps(
    user: CurrentUser, db: DbSession,
    status: Optional[str] = None, q: Optional[str] = None,
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=200), sort: str = "-updated_at",
):
    result = await application_service.list_applications(db, user.id, status, q, page, page_size, sort)
    return {
        "items": [ApplicationRead.model_validate(a) for a in result.items],
        "total": result.total, "page": result.page, "page_size": result.page_size, "pages": result.pages,
    }

@router.get("/upcoming-interviews", response_model=List[ApplicationRead])
async def upcoming(user: CurrentUser, db: DbSession):
    return await application_service.upcoming_interviews(db, user.id)

@router.post("", response_model=ApplicationRead, status_code=201)
async def create_app(payload: ApplicationCreate, user: CurrentUser, db: DbSession):
    return await application_service.create_application(db, user.id, payload)

@router.get("/{app_id}", response_model=ApplicationRead)
async def get_app(app_id: UUID, user: CurrentUser, db: DbSession):
    return await application_service.get_application(db, user.id, app_id)

@router.patch("/{app_id}", response_model=ApplicationRead)
async def update_app(app_id: UUID, payload: ApplicationUpdate, user: CurrentUser, db: DbSession):
    return await application_service.update_application(db, user.id, app_id, payload)

@router.delete("/{app_id}", status_code=204)
async def delete_app(app_id: UUID, user: CurrentUser, db: DbSession):
    await application_service.delete_application(db, user.id, app_id)
