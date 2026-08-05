"""Email repository."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import EmailMessage, GmailCredential
from app.repositories.base import BaseRepository
from app.schemas.email import EmailFilter


class EmailRepository(BaseRepository[EmailMessage]):
    model = EmailMessage

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    def _apply_filters(self, stmt, user_id: UUID, filters: EmailFilter):
        stmt = stmt.where(EmailMessage.user_id == user_id)
        if filters.category:
            stmt = stmt.where(EmailMessage.category == filters.category)
        if filters.application_id:
            stmt = stmt.where(EmailMessage.application_id == filters.application_id)
        if filters.is_read is not None:
            stmt = stmt.where(EmailMessage.is_read == filters.is_read)
        if filters.received_after:
            stmt = stmt.where(EmailMessage.received_at >= filters.received_after)
        if filters.received_before:
            stmt = stmt.where(EmailMessage.received_at <= filters.received_before)
        if filters.query:
            pattern = f"%{filters.query}%"
            stmt = stmt.where(
                EmailMessage.subject.ilike(pattern) | EmailMessage.sender.ilike(pattern)
            )
        return stmt

    async def list_filtered(
        self, user_id: UUID, filters: EmailFilter, offset: int = 0, limit: int = 20
    ) -> list[EmailMessage]:
        stmt = select(EmailMessage).order_by(EmailMessage.received_at.desc())
        stmt = self._apply_filters(stmt, user_id, filters)
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_filtered(self, user_id: UUID, filters: EmailFilter) -> int:
        stmt = select(EmailMessage)
        stmt = self._apply_filters(stmt, user_id, filters)
        return await self.count(stmt)

    async def get_by_gmail_id(self, user_id: UUID, gmail_message_id: str) -> Optional[EmailMessage]:
        stmt = select(EmailMessage).where(
            EmailMessage.user_id == user_id,
            EmailMessage.gmail_message_id == gmail_message_id,
        )
        return await self.get_one_or_none(stmt)


class GmailCredentialRepository(BaseRepository[GmailCredential]):
    model = GmailCredential

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def get_by_user_id(self, user_id: UUID) -> Optional[GmailCredential]:
        stmt = select(GmailCredential).where(GmailCredential.user_id == user_id)
        return await self.get_one_or_none(stmt)

    async def upsert(
        self,
        user_id: UUID,
        email_address: str,
        access_token_encrypted: str,
        refresh_token_encrypted: Optional[str] = None,
        scopes: Optional[list[str]] = None,
        token_expires_at: Optional[datetime] = None,
    ) -> GmailCredential:
        cred = await self.get_by_user_id(user_id)
        if cred:
            cred.email_address = email_address
            cred.access_token_encrypted = access_token_encrypted
            if refresh_token_encrypted:
                cred.refresh_token_encrypted = refresh_token_encrypted
            if scopes:
                cred.scopes = scopes
            if token_expires_at:
                cred.token_expires_at = token_expires_at
            cred.is_active = True
            await self.session.flush()
            return cred
        return await self.create(
            user_id=user_id,
            email_address=email_address,
            access_token_encrypted=access_token_encrypted,
            refresh_token_encrypted=refresh_token_encrypted,
            scopes=scopes or [],
            token_expires_at=token_expires_at,
        )

    async def list_active(self) -> list[GmailCredential]:
        stmt = select(GmailCredential).where(GmailCredential.is_active.is_(True))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
