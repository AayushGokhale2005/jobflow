"""User repository."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import OAuthAccount, User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email)
        return await self.get_one_or_none(stmt)

    async def get_with_relations(self, user_id: UUID) -> Optional[User]:
        stmt = (
            select(User)
            .where(User.id == user_id)
            .options(
                selectinload(User.profile),
                selectinload(User.settings),
                selectinload(User.oauth_accounts),
            )
        )
        return await self.get_one_or_none(stmt)

    async def upsert_oauth_account(
        self,
        user_id: UUID,
        provider: str,
        provider_user_id: str,
        access_token_encrypted: Optional[str] = None,
        refresh_token_encrypted: Optional[str] = None,
        scopes: Optional[list[str]] = None,
    ) -> OAuthAccount:
        stmt = select(OAuthAccount).where(
            OAuthAccount.provider == provider,
            OAuthAccount.provider_user_id == provider_user_id,
        )
        account = await self.get_one_or_none(stmt)
        if account:
            if access_token_encrypted:
                account.access_token_encrypted = access_token_encrypted
            if refresh_token_encrypted:
                account.refresh_token_encrypted = refresh_token_encrypted
            if scopes is not None:
                account.scopes = scopes
            await self.session.flush()
            return account

        account = OAuthAccount(
            user_id=user_id,
            provider=provider,
            provider_user_id=provider_user_id,
            access_token_encrypted=access_token_encrypted,
            refresh_token_encrypted=refresh_token_encrypted,
            scopes=scopes or [],
        )
        self.session.add(account)
        await self.session.flush()
        return account
