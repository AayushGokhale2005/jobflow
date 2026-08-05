"""Analytics repository."""

from datetime import date
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AnalyticsSnapshot
from app.repositories.base import BaseRepository


class AnalyticsRepository(BaseRepository[AnalyticsSnapshot]):
    model = AnalyticsSnapshot

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def get_latest(self, user_id: UUID) -> Optional[AnalyticsSnapshot]:
        stmt = (
            select(AnalyticsSnapshot)
            .where(AnalyticsSnapshot.user_id == user_id)
            .order_by(AnalyticsSnapshot.snapshot_date.desc())
            .limit(1)
        )
        return await self.get_one_or_none(stmt)

    async def get_by_date(self, user_id: UUID, snapshot_date: date) -> Optional[AnalyticsSnapshot]:
        stmt = select(AnalyticsSnapshot).where(
            AnalyticsSnapshot.user_id == user_id,
            AnalyticsSnapshot.snapshot_date == snapshot_date,
        )
        return await self.get_one_or_none(stmt)

    async def upsert_snapshot(
        self, user_id: UUID, snapshot_date: date, metrics: dict
    ) -> AnalyticsSnapshot:
        existing = await self.get_by_date(user_id, snapshot_date)
        if existing:
            existing.metrics = metrics
            await self.session.flush()
            return existing
        return await self.create(user_id=user_id, snapshot_date=snapshot_date, metrics=metrics)
