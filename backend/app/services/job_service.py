
from typing import Optional
from uuid import UUID
from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Company, Job, JobMatch, Profile, Resume
from app.schemas.common import PaginatedResponse
from app.schemas.job import JobFilter
from app.services.matching_service import score_job

async def list_jobs(db: AsyncSession, user_id: UUID, filters: JobFilter):
    stmt = select(Job).where(Job.is_active.is_(True)).options(selectinload(Job.company))
    count_stmt = select(func.count()).select_from(Job).where(Job.is_active.is_(True))
    if filters.q:
        like = f"%{filters.q}%"
        stmt = stmt.join(Company, Company.id == Job.company_id)
        count_stmt = count_stmt.join(Company, Company.id == Job.company_id)
        cond = or_(
            Job.title.ilike(like),
            Company.name.ilike(like),
            Job.location.ilike(like),
            Job.city.ilike(like),
            Job.country.ilike(like),
            Job.description.ilike(like) if len(filters.q.strip()) >= 4 else Job.title.ilike(like),
        )
        stmt = stmt.where(cond)
        count_stmt = count_stmt.where(cond)
    if filters.country:
        stmt = stmt.where(Job.country.ilike(filters.country))
        count_stmt = count_stmt.where(Job.country.ilike(filters.country))
    if filters.role:
        stmt = stmt.where(Job.title.ilike(f"%{filters.role}%"))
        count_stmt = count_stmt.where(Job.title.ilike(f"%{filters.role}%"))
    if filters.work_mode:
        stmt = stmt.where(Job.work_mode == filters.work_mode)
        count_stmt = count_stmt.where(Job.work_mode == filters.work_mode)
    if filters.salary_min is not None:
        stmt = stmt.where((Job.salary_max >= filters.salary_min) | (Job.salary_min >= filters.salary_min))
        count_stmt = count_stmt.where((Job.salary_max >= filters.salary_min) | (Job.salary_min >= filters.salary_min))
    if filters.salary_max is not None:
        stmt = stmt.where((Job.salary_min <= filters.salary_max) | (Job.salary_max <= filters.salary_max))
        count_stmt = count_stmt.where((Job.salary_min <= filters.salary_max) | (Job.salary_max <= filters.salary_max))
    if filters.posted_after:
        stmt = stmt.where(Job.posted_at >= filters.posted_after)
        count_stmt = count_stmt.where(Job.posted_at >= filters.posted_after)

    total = (await db.execute(count_stmt)).scalar() or 0
    result = await db.execute(
        stmt.order_by(Job.posted_at.desc().nullslast()).offset((filters.page - 1) * filters.page_size).limit(filters.page_size)
    )
    jobs = list(result.scalars().unique().all())

    profile = (await db.execute(select(Profile).where(Profile.user_id == user_id))).scalar_one_or_none()
    resume = None
    if profile and profile.default_resume_id:
        resume = (await db.execute(select(Resume).where(Resume.id == profile.default_resume_id))).scalar_one_or_none()
    if not resume:
        resume = (await db.execute(select(Resume).where(Resume.user_id == user_id, Resume.is_default.is_(True)))).scalar_one_or_none()

    for job in jobs:
        scored = score_job(job, profile, resume)
        job.match_score = scored["score"]  # type: ignore[attr-defined]
        # upsert match row
        existing = (await db.execute(select(JobMatch).where(JobMatch.user_id == user_id, JobMatch.job_id == job.id))).scalar_one_or_none()
        if not existing:
            existing = JobMatch(user_id=user_id, job_id=job.id, score=scored["score"], explanation=scored["explanation"], factors=scored["factors"])
            db.add(existing)
        else:
            existing.score = scored["score"]
            existing.explanation = scored["explanation"]
            existing.factors = scored["factors"]
        job.match = existing  # type: ignore[attr-defined]
    await db.flush()

    if filters.sort == "match":
        jobs.sort(key=lambda j: getattr(j, "match_score", 0) or 0, reverse=True)
    elif filters.sort == "salary":
        jobs.sort(key=lambda j: j.salary_max or j.salary_min or 0, reverse=True)

    return PaginatedResponse.of(jobs, total, filters.page, filters.page_size)

async def get_job(db: AsyncSession, job_id: UUID) -> Job:
    result = await db.execute(select(Job).where(Job.id == job_id).options(selectinload(Job.company)))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(404, "Job not found")
    return job

async def get_or_compute_match(db: AsyncSession, user_id: UUID, job_id: UUID) -> JobMatch:
    job = await get_job(db, job_id)
    profile = (await db.execute(select(Profile).where(Profile.user_id == user_id))).scalar_one_or_none()
    resume = (await db.execute(select(Resume).where(Resume.user_id == user_id, Resume.is_default.is_(True)))).scalar_one_or_none()
    scored = score_job(job, profile, resume)
    existing = (await db.execute(select(JobMatch).where(JobMatch.user_id == user_id, JobMatch.job_id == job_id))).scalar_one_or_none()
    if not existing:
        existing = JobMatch(user_id=user_id, job_id=job_id, score=scored["score"], explanation=scored["explanation"], factors=scored["factors"])
        db.add(existing)
    else:
        existing.score = scored["score"]
        existing.explanation = scored["explanation"]
        existing.factors = scored["factors"]
    await db.flush()
    await db.refresh(existing)
    return existing
