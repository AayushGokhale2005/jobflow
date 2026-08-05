
from uuid import UUID
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Profile, User
from app.schemas.profile import ProfileUpdate

async def get_profile(db: AsyncSession, user_id: UUID) -> Profile:
    result = await db.execute(select(Profile).where(Profile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if not profile:
        profile = Profile(user_id=user_id)
        db.add(profile)
        await db.flush()
        await db.refresh(profile)
    return profile

async def update_profile(db: AsyncSession, user: User, payload: ProfileUpdate) -> Profile:
    profile = await get_profile(db, user.id)
    data = payload.model_dump(exclude_unset=True)
    full_name = data.pop("full_name", None)
    if full_name is not None:
        user.full_name = full_name
    for k, v in data.items():
        setattr(profile, k, v)
    await db.flush()
    await db.refresh(profile)
    return profile
