"""Application repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Application, ApplicationTimeline
from app.repositories.base import BaseRepository


class ApplicationRepository(BaseRepository[Application]):
    model = Application

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_by_user(
        self,
        user_id: UUID,
        *,
        status: Optional[str] = None,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Application]:
        stmt = (
            select(Application)
            .where(Application.user_id == user_id)
            .options(selectinload(Application.timeline))
            .order_by(Application.updated_at.desc())
        )
        if status:
            stmt = stmt.where(Application.status == status)
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_user(self, user_id: UUID, status: Optional[str] = None) -> int:
        stmt = select(Application).where(Application.user_id == user_id)
        if status:
            stmt = stmt.where(Application.status == status)
        return await self.count(stmt)

    async def get_with_timeline(self, application_id: UUID, user_id: UUID) -> Optional[Application]:
        stmt = (
            select(Application)
            .where(Application.id == application_id, Application.user_id == user_id)
            .options(selectinload(Application.timeline))
        )
        return await self.get_one_or_none(stmt)

    async def list_by_status(self, user_id: UUID) -> list[Application]:
        stmt = (
            select(Application)
            .where(Application.user_id == user_id)
            .options(selectinload(Application.timeline))
            .order_by(Application.updated_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add_timeline_entry(
        self,
        application_id: UUID,
        to_status: str,
        from_status: Optional[str] = None,
        note: Optional[str] = None,
        source: str = "manual",
    ) -> ApplicationTimeline:
        entry = ApplicationTimeline(
            application_id=application_id,
            from_status=from_status,
            to_status=to_status,
            note=note,
            source=source,
        )
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def list_all_for_user(self, user_id: UUID) -> list[Application]:
        stmt = select(Application).where(Application.user_id == user_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
