
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.enums import OAuthProvider, Role
from app.core.security import (
    create_access_token, create_refresh_token, decode_token,
    encrypt_token, hash_password, verify_password,
)
from app.models import OAuthAccount, Profile, User, UserSettings
from app.schemas.auth import TokenResponse, UserResponse

async def _ensure_defaults(db: AsyncSession, user: User) -> User:
    profile = (
        await db.execute(select(Profile).where(Profile.user_id == user.id))
    ).scalar_one_or_none()
    if profile is None:
        db.add(Profile(user_id=user.id))
    settings = (
        await db.execute(select(UserSettings).where(UserSettings.user_id == user.id))
    ).scalar_one_or_none()
    if settings is None:
        db.add(UserSettings(user_id=user.id))
    await db.flush()
    result = await db.execute(
        select(User).where(User.id == user.id).options(
            selectinload(User.profile), selectinload(User.settings)
        )
    )
    return result.scalar_one()

def issue_tokens(user: User) -> TokenResponse:
    return TokenResponse(
        access_token=create_access_token(user.id, extra_claims={"role": user.role, "email": user.email}),
        refresh_token=create_refresh_token(user.id),
    )

async def register_user(db: AsyncSession, email: str, password: str, full_name: Optional[str] = None) -> TokenResponse:
    existing = await db.execute(select(User).where(User.email == email.lower()))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        email=email.lower(),
        full_name=full_name,
        hashed_password=hash_password(password),
        role=Role.USER.value,
        last_login_at=datetime.now(timezone.utc),
    )
    db.add(user)
    await db.flush()
    await _ensure_defaults(db, user)
    return issue_tokens(user)

async def login_user(db: AsyncSession, email: str, password: str) -> TokenResponse:
    result = await db.execute(select(User).where(User.email == email.lower()))
    user = result.scalar_one_or_none()
    if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")
    user.last_login_at = datetime.now(timezone.utc)
    await _ensure_defaults(db, user)
    return issue_tokens(user)

async def refresh_tokens(db: AsyncSession, refresh_token: str) -> TokenResponse:
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise ValueError("wrong type")
        user_id = UUID(payload["sub"])
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc
    result = await db.execute(select(User).where(User.id == user_id, User.is_active.is_(True)))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return issue_tokens(user)

async def upsert_oauth_user(
    db: AsyncSession,
    provider: OAuthProvider,
    provider_user_id: str,
    email: str,
    full_name: Optional[str],
    avatar_url: Optional[str],
    access_token: Optional[str],
    refresh_token: Optional[str],
) -> TokenResponse:
    if not email:
        raise HTTPException(status_code=400, detail="OAuth provider did not return an email")
    result = await db.execute(
        select(OAuthAccount).where(
            OAuthAccount.provider == provider.value,
            OAuthAccount.provider_user_id == provider_user_id,
        )
    )
    account = result.scalar_one_or_none()
    if account:
        user_result = await db.execute(select(User).where(User.id == account.user_id))
        user = user_result.scalar_one()
    else:
        user_result = await db.execute(select(User).where(User.email == email.lower()))
        user = user_result.scalar_one_or_none()
        if not user:
            user = User(email=email.lower(), full_name=full_name, avatar_url=avatar_url, role=Role.USER.value)
            db.add(user)
            await db.flush()
        account = OAuthAccount(user_id=user.id, provider=provider.value, provider_user_id=provider_user_id)
        db.add(account)
    if access_token:
        account.access_token_encrypted = encrypt_token(access_token)
    if refresh_token:
        account.refresh_token_encrypted = encrypt_token(refresh_token)
    user.full_name = user.full_name or full_name
    user.avatar_url = avatar_url or user.avatar_url
    user.last_login_at = datetime.now(timezone.utc)
    await db.flush()
    await _ensure_defaults(db, user)
    return issue_tokens(user)

def to_user_response(user: User) -> UserResponse:
    return UserResponse.model_validate(user)
