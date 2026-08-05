
from fastapi import APIRouter
from app.core.deps import CurrentUser, DbSession
from app.schemas.profile import ProfileRead, ProfileUpdate
from app.services import profile_service

router = APIRouter(prefix="/profile", tags=["profile"])

@router.get("", response_model=ProfileRead)
async def get_profile(user: CurrentUser, db: DbSession):
    return await profile_service.get_profile(db, user.id)

@router.patch("", response_model=ProfileRead)
async def update_profile(payload: ProfileUpdate, user: CurrentUser, db: DbSession):
    return await profile_service.update_profile(db, user, payload)
