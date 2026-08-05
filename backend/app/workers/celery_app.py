
from celery import Celery
from celery.schedules import crontab
from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "jobflow",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "discover-jobs-hourly": {
            "task": "app.workers.tasks.discover_jobs_task",
            "schedule": crontab(minute=0),
        },
        "sync-gmail-periodic": {
            "task": "app.workers.tasks.sync_all_gmail_task",
            "schedule": crontab(minute=f"*/{max(5, settings.email_sync_interval_minutes)}"),
        },
        "refresh-analytics-daily": {
            "task": "app.workers.tasks.refresh_all_analytics_task",
            "schedule": crontab(hour=6, minute=0),
        },
        "daily-summary": {
            "task": "app.workers.tasks.send_daily_summaries_task",
            "schedule": crontab(hour=8, minute=0),
        },
    },
)
