
from datetime import datetime
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Query
from app.core.deps import CurrentUser, DbSession
from app.schemas.job import JobFilter, JobMatchRead, JobRead
from app.services import job_discovery_service, job_service

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.get("", response_model=dict)
async def list_jobs(
    user: CurrentUser, db: DbSession,
    q: Optional[str] = None, country: Optional[str] = None, role: Optional[str] = None,
    work_mode: Optional[str] = None, salary_min: Optional[int] = None, salary_max: Optional[int] = None,
    posted_after: Optional[datetime] = None, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    sort: Optional[str] = "match",
):
    filters = JobFilter(
        q=q, country=country, role=role, work_mode=work_mode, salary_min=salary_min,
        salary_max=salary_max, posted_after=posted_after, page=page, page_size=page_size, sort=sort,
    )
    result = await job_service.list_jobs(db, user.id, filters)
    return {
        "items": [JobRead.model_validate(j) for j in result.items],
        "total": result.total, "page": result.page, "page_size": result.page_size, "pages": result.pages,
    }

@router.get("/{job_id}", response_model=JobRead)
async def get_job(job_id: UUID, user: CurrentUser, db: DbSession):
    return await job_service.get_job(db, job_id)

@router.get("/{job_id}/match", response_model=JobMatchRead)
async def match_job(job_id: UUID, user: CurrentUser, db: DbSession):
    return await job_service.get_or_compute_match(db, user.id, job_id)

@router.post("/discover")
async def discover(user: CurrentUser, db: DbSession):
    return await job_discovery_service.discover_jobs(db)
