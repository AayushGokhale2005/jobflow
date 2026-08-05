
from fastapi import APIRouter
from app.api.v1 import (
    analytics, applications, auth, cover_letters, emails, gmail,
    jobs, notifications, profile, resumes, search, settings,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(resumes.router)
api_router.include_router(jobs.router)
api_router.include_router(applications.router)
api_router.include_router(cover_letters.router)
api_router.include_router(gmail.router)
api_router.include_router(emails.router)
api_router.include_router(notifications.router)
api_router.include_router(settings.router)
api_router.include_router(analytics.router)
api_router.include_router(search.router)
