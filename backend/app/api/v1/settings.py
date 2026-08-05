
from fastapi import APIRouter
from app.core.deps import CurrentUser, DbSession
from app.schemas.settings import SettingsRead, SettingsUpdate
from app.services import settings_service

router = APIRouter(prefix="/settings", tags=["settings"])

@router.get("", response_model=SettingsRead)
async def get_settings(user: CurrentUser, db: DbSession):
    row = await settings_service.get_settings_row(db, user.id)
    return settings_service.to_settings_read(row)

@router.patch("", response_model=SettingsRead)
async def update_settings(payload: SettingsUpdate, user: CurrentUser, db: DbSession):
    return await settings_service.update_settings(db, user.id, payload)
