
from fastapi import APIRouter
from app.core.deps import CurrentUser, DbSession
from app.schemas.analytics import AnalyticsOverview, DashboardStats
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/stats", response_model=DashboardStats)
async def stats(user: CurrentUser, db: DbSession):
    return await analytics_service.dashboard_stats(db, user.id)

@router.get("/overview", response_model=AnalyticsOverview)
async def overview(user: CurrentUser, db: DbSession):
    return await analytics_service.analytics_overview(db, user.id)
