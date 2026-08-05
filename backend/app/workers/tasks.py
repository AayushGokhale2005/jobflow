
import asyncio
from uuid import UUID
from app.workers.celery_app import celery_app
from app.core.database import SyncSessionLocal, AsyncSessionLocal

def _run(coro):
    return asyncio.get_event_loop().run_until_complete(coro)

async def _discover():
    from app.services import job_discovery_service
    async with AsyncSessionLocal() as db:
        result = await job_discovery_service.discover_jobs(db)
        await db.commit()
        return result

@celery_app.task(name="app.workers.tasks.discover_jobs_task")
def discover_jobs_task():
    return _run(_discover())

async def _sync_user(user_id: UUID):
    from app.services import gmail_service
    async with AsyncSessionLocal() as db:
        try:
            synced = await gmail_service.sync_emails(db, user_id)
            await db.commit()
            return synced
        except Exception as exc:
            await db.rollback()
            return {"error": str(exc)}

@celery_app.task(name="app.workers.tasks.sync_gmail_task")
def sync_gmail_task(user_id: str):
    return _run(_sync_user(UUID(user_id)))

async def _sync_all():
    from sqlalchemy import select
    from app.models import GmailCredential
    async with AsyncSessionLocal() as db:
        creds = (await db.execute(select(GmailCredential).where(GmailCredential.is_active.is_(True)))).scalars().all()
        results = {}
        for cred in creds:
            try:
                results[str(cred.user_id)] = await gmail_service_sync(db, cred.user_id)
            except Exception as exc:
                results[str(cred.user_id)] = str(exc)
        await db.commit()
        return results

async def gmail_service_sync(db, user_id):
    from app.services import gmail_service
    return await gmail_service.sync_emails(db, user_id)

@celery_app.task(name="app.workers.tasks.sync_all_gmail_task")
def sync_all_gmail_task():
    return _run(_sync_all())

async def _pdf(letter_id: str):
    from sqlalchemy import select
    from app.models import CoverLetter
    from app.services import cover_letter_service
    async with AsyncSessionLocal() as db:
        letter = (await db.execute(select(CoverLetter).where(CoverLetter.id == UUID(letter_id)))).scalar_one_or_none()
        if not letter:
            return {"error": "not found"}
        await cover_letter_service.ensure_pdf(db, letter)
        await db.commit()
        return {"id": letter_id, "pdf": letter.pdf_storage_key}

@celery_app.task(name="app.workers.tasks.generate_cover_letter_pdf_task")
def generate_cover_letter_pdf_task(letter_id: str):
    return _run(_pdf(letter_id))

async def _refresh_all():
    from sqlalchemy import select
    from app.models import User
    from app.services import analytics_service
    async with AsyncSessionLocal() as db:
        users = (await db.execute(select(User.id).where(User.is_active.is_(True)))).scalars().all()
        for uid in users:
            await analytics_service.refresh_analytics_snapshot(db, uid)
        await db.commit()
        return {"users": len(users)}

@celery_app.task(name="app.workers.tasks.refresh_all_analytics_task")
def refresh_all_analytics_task():
    return _run(_refresh_all())

async def _daily_summaries():
    from sqlalchemy import select
    from app.models import User, UserSettings, Notification
    from app.services import analytics_service
    async with AsyncSessionLocal() as db:
        rows = (await db.execute(
            select(User, UserSettings).join(UserSettings, UserSettings.user_id == User.id)
            .where(User.is_active.is_(True), UserSettings.notify_daily_summary.is_(True))
        )).all()
        for user, settings in rows:
            stats = await analytics_service.dashboard_stats(db, user.id)
            db.add(Notification(
                user_id=user.id,
                type="daily_summary",
                title="Daily JobFlow summary",
                body=f"{stats.total_applications} apps · {stats.interviews} interviews · {stats.pending} pending",
                link="/dashboard",
                metadata_json=stats.model_dump(),
            ))
        await db.commit()
        return {"sent": len(rows)}

@celery_app.task(name="app.workers.tasks.send_daily_summaries_task")
def send_daily_summaries_task():
    return _run(_daily_summaries())
