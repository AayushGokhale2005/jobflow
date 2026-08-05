
from uuid import UUID
from fastapi import APIRouter, Query
from app.core.deps import CurrentUser, DbSession
from app.schemas.notification import NotificationRead
from app.services import notification_service

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("", response_model=dict)
async def list_notifications(user: CurrentUser, db: DbSession, unread_only: bool = False, page: int = Query(1, ge=1)):
    result = await notification_service.list_notifications(db, user.id, unread_only, page)
    return {
        "items": [NotificationRead.model_validate(n) for n in result.items],
        "total": result.total, "page": result.page, "page_size": result.page_size, "pages": result.pages,
    }

@router.patch("/{notification_id}/read", response_model=NotificationRead)
async def mark_read(notification_id: UUID, user: CurrentUser, db: DbSession):
    return await notification_service.mark_read(db, user.id, notification_id)

@router.post("/read-all")
async def mark_all(user: CurrentUser, db: DbSession):
    await notification_service.mark_all_read(db, user.id)
    return {"message": "ok"}
