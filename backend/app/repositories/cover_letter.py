"""Cover letter repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CoverLetter
from app.repositories.base import BaseRepository


class CoverLetterRepository(BaseRepository[CoverLetter]):
    model = CoverLetter

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_by_user(self, user_id: UUID, offset: int = 0, limit: int = 20) -> list[CoverLetter]:
        stmt = (
            select(CoverLetter)
            .where(CoverLetter.user_id == user_id)
            .order_by(CoverLetter.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_user(self, user_id: UUID) -> int:
        stmt = select(CoverLetter).where(CoverLetter.user_id == user_id)
        return await self.count(stmt)

    async def get_for_user(self, cover_letter_id: UUID, user_id: UUID) -> Optional[CoverLetter]:
        stmt = select(CoverLetter).where(
            CoverLetter.id == cover_letter_id, CoverLetter.user_id == user_id
        )
        return await self.get_one_or_none(stmt)
