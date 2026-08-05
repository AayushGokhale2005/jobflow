
from typing import Optional
from uuid import UUID
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Notification
from app.schemas.common import PaginatedResponse

async def list_notifications(db: AsyncSession, user_id: UUID, unread_only: bool = False, page: int = 1, page_size: int = 20):
    stmt = select(Notification).where(Notification.user_id == user_id)
    count_stmt = select(func.count()).select_from(Notification).where(Notification.user_id == user_id)
    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
        count_stmt = count_stmt.where(Notification.is_read.is_(False))
    total = (await db.execute(count_stmt)).scalar() or 0
    items = list((await db.execute(
        stmt.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )).scalars().all())
    return PaginatedResponse.of(items, total, page, page_size)

async def mark_read(db: AsyncSession, user_id: UUID, notification_id: UUID) -> Notification:
    result = await db.execute(select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id))
    n = result.scalar_one_or_none()
    if not n:
        from fastapi import HTTPException
        raise HTTPException(404, "Notification not found")
    n.is_read = True
    await db.flush()
    return n

async def mark_all_read(db: AsyncSession, user_id: UUID) -> None:
    await db.execute(
        update(Notification).where(Notification.user_id == user_id, Notification.is_read.is_(False)).values(is_read=True)
    )
    await db.flush()
