
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import encrypt_token
from app.models import UserSettings
from app.schemas.settings import SettingsRead, SettingsUpdate

async def get_settings_row(db: AsyncSession, user_id: UUID) -> UserSettings:
    result = await db.execute(select(UserSettings).where(UserSettings.user_id == user_id))
    row = result.scalar_one_or_none()
    if not row:
        row = UserSettings(user_id=user_id)
        db.add(row)
        await db.flush()
        await db.refresh(row)
    return row

def to_settings_read(row: UserSettings) -> SettingsRead:
    return SettingsRead(
        id=row.id,
        user_id=row.user_id,
        has_ollama_api_key=bool(row.ollama_api_key_encrypted),
        default_ai_model=row.default_ai_model,
        resume_template=row.resume_template,
        cover_letter_template=row.cover_letter_template,
        email_sync_frequency_minutes=row.email_sync_frequency_minutes,
        notify_new_matching_jobs=row.notify_new_matching_jobs,
        notify_interview_invitations=row.notify_interview_invitations,
        notify_assessment_deadlines=row.notify_assessment_deadlines,
        notify_application_reminders=row.notify_application_reminders,
        notify_daily_summary=row.notify_daily_summary,
        dark_mode=row.dark_mode,
        timezone=row.timezone,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )

async def update_settings(db: AsyncSession, user_id: UUID, payload: SettingsUpdate) -> SettingsRead:
    row = await get_settings_row(db, user_id)
    data = payload.model_dump(exclude_unset=True)
    if "ollama_api_key" in data:
        api_key = data.pop("ollama_api_key")
        row.ollama_api_key_encrypted = encrypt_token(api_key) if api_key else None
    for k, v in data.items():
        setattr(row, k, v)
    await db.flush()
    await db.refresh(row)
    return to_settings_read(row)
