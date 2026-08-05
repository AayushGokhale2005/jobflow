"""Resume repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Resume
from app.repositories.base import BaseRepository


class ResumeRepository(BaseRepository[Resume]):
    model = Resume

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_by_user(
        self, user_id: UUID, offset: int = 0, limit: int = 20
    ) -> list[Resume]:
        stmt = (
            select(Resume)
            .where(Resume.user_id == user_id)
            .order_by(Resume.is_default.desc(), Resume.updated_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_user(self, user_id: UUID) -> int:
        stmt = select(Resume).where(Resume.user_id == user_id)
        return await self.count(stmt)

    async def get_default(self, user_id: UUID) -> Optional[Resume]:
        stmt = select(Resume).where(Resume.user_id == user_id, Resume.is_default.is_(True))
        return await self.get_one_or_none(stmt)

    async def clear_default(self, user_id: UUID) -> None:
        await self.session.execute(
            update(Resume).where(Resume.user_id == user_id).values(is_default=False)
        )
