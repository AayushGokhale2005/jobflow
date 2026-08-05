
from datetime import date
from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Application, ApplicationTimeline
from app.schemas.application import ApplicationCreate, ApplicationUpdate
from app.schemas.common import PaginatedResponse

async def list_applications(
    db: AsyncSession, user_id: UUID, status: Optional[str] = None, q: Optional[str] = None,
    page: int = 1, page_size: int = 20, sort: str = "-updated_at",
) -> PaginatedResponse:
    stmt = select(Application).where(Application.user_id == user_id)
    count_stmt = select(func.count()).select_from(Application).where(Application.user_id == user_id)
    if status:
        stmt = stmt.where(Application.status == status)
        count_stmt = count_stmt.where(Application.status == status)
    if q:
        like = f"%{q}%"
        stmt = stmt.where((Application.company_name.ilike(like)) | (Application.role.ilike(like)))
        count_stmt = count_stmt.where((Application.company_name.ilike(like)) | (Application.role.ilike(like)))
    total = (await db.execute(count_stmt)).scalar() or 0
    order = Application.updated_at.desc() if sort.startswith("-") else Application.updated_at.asc()
    if "applied" in sort:
        order = Application.applied_at.desc().nullslast() if sort.startswith("-") else Application.applied_at.asc().nullslast()
    result = await db.execute(
        stmt.options(selectinload(Application.timeline)).order_by(order).offset((page - 1) * page_size).limit(page_size)
    )
    items = list(result.scalars().unique().all())
    return PaginatedResponse.of(items, total, page, page_size)

async def get_application(db: AsyncSession, user_id: UUID, app_id: UUID) -> Application:
    result = await db.execute(
        select(Application).where(Application.id == app_id, Application.user_id == user_id)
        .options(selectinload(Application.timeline))
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(404, "Application not found")
    return app

async def create_application(db: AsyncSession, user_id: UUID, payload: ApplicationCreate) -> Application:
    app = Application(user_id=user_id, **payload.model_dump())
    if app.applied_at is None and app.status in {"applied", "pending"}:
        app.applied_at = date.today()
    db.add(app)
    await db.flush()
    db.add(ApplicationTimeline(application_id=app.id, from_status=None, to_status=app.status, source="manual", note="Created"))
    await db.flush()
    return await get_application(db, user_id, app.id)

async def update_application(db: AsyncSession, user_id: UUID, app_id: UUID, payload: ApplicationUpdate) -> Application:
    app = await get_application(db, user_id, app_id)
    data = payload.model_dump(exclude_unset=True)
    old_status = app.status
    for k, v in data.items():
        setattr(app, k, v)
    if "status" in data and data["status"] != old_status:
        db.add(ApplicationTimeline(
            application_id=app.id, from_status=old_status, to_status=data["status"], source="manual"
        ))
    await db.flush()
    return await get_application(db, user_id, app_id)

async def delete_application(db: AsyncSession, user_id: UUID, app_id: UUID) -> None:
    app = await get_application(db, user_id, app_id)
    await db.delete(app)
    await db.flush()

async def upcoming_interviews(db: AsyncSession, user_id: UUID) -> List[Application]:
    result = await db.execute(
        select(Application).where(Application.user_id == user_id, Application.status == "interview")
        .options(selectinload(Application.timeline))
        .order_by(Application.updated_at.desc()).limit(20)
    )
    return list(result.scalars().unique().all())
