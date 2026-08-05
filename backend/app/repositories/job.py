"""Job and company repository."""

import re
from typing import Optional
from uuid import UUID

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Company, Job, JobMatch
from app.repositories.base import BaseRepository
from app.schemas.job import JobFilter


def _slugify(name: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", name.lower())
    slug = re.sub(r"[-\s]+", "-", slug).strip("-")
    return slug[:255] or "company"


class CompanyRepository(BaseRepository[Company]):
    model = Company

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def get_by_slug(self, slug: str) -> Optional[Company]:
        stmt = select(Company).where(Company.slug == slug)
        return await self.get_one_or_none(stmt)

    async def get_or_create(
        self,
        name: str,
        *,
        ats_provider: Optional[str] = None,
        ats_board_token: Optional[str] = None,
        website: Optional[str] = None,
        logo_url: Optional[str] = None,
    ) -> Company:
        slug = _slugify(name)
        company = await self.get_by_slug(slug)
        if company:
            if ats_provider and not company.ats_provider:
                company.ats_provider = ats_provider
            if ats_board_token and not company.ats_board_token:
                company.ats_board_token = ats_board_token
            await self.session.flush()
            return company
        return await self.create(
            name=name,
            slug=slug,
            ats_provider=ats_provider,
            ats_board_token=ats_board_token,
            website=website,
            logo_url=logo_url,
        )


class JobRepository(BaseRepository[Job]):
    model = Job

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    def _apply_filters(self, stmt, filters: JobFilter):
        if filters.is_active is not None:
            stmt = stmt.where(Job.is_active == filters.is_active)
        if filters.country:
            stmt = stmt.where(Job.country.ilike(f"%{filters.country}%"))
        if filters.city:
            stmt = stmt.where(Job.city.ilike(f"%{filters.city}%"))
        if filters.work_mode:
            stmt = stmt.where(Job.work_mode == filters.work_mode)
        if filters.ats_provider:
            stmt = stmt.where(Job.ats_provider == filters.ats_provider)
        if filters.company_id:
            stmt = stmt.where(Job.company_id == filters.company_id)
        if filters.min_salary is not None:
            stmt = stmt.where(or_(Job.salary_max.is_(None), Job.salary_max >= filters.min_salary))
        if filters.visa_sponsorship is not None:
            stmt = stmt.where(Job.visa_sponsorship == filters.visa_sponsorship)
        if filters.technologies:
            stmt = stmt.where(Job.technologies.overlap(filters.technologies))
        if filters.query:
            pattern = f"%{filters.query}%"
            stmt = stmt.where(
                or_(
                    Job.title.ilike(pattern),
                    Job.description.ilike(pattern),
                    Job.location.ilike(pattern),
                )
            )
        return stmt

    async def list_filtered(
        self, filters: JobFilter, offset: int = 0, limit: int = 20
    ) -> list[Job]:
        stmt = (
            select(Job)
            .options(selectinload(Job.company))
            .order_by(Job.posted_at.desc().nullslast(), Job.created_at.desc())
        )
        stmt = self._apply_filters(stmt, filters)
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_filtered(self, filters: JobFilter) -> int:
        stmt = select(Job)
        stmt = self._apply_filters(stmt, filters)
        return await self.count(stmt)

    async def get_by_external(self, external_id: str, ats_provider: str) -> Optional[Job]:
        stmt = select(Job).where(
            Job.external_id == external_id,
            Job.ats_provider == ats_provider,
        )
        return await self.get_one_or_none(stmt)

    async def upsert_job(self, company_id: UUID, data: dict) -> Job:
        existing = await self.get_by_external(data["external_id"], data["ats_provider"])
        if existing:
            for key, value in data.items():
                if key not in ("external_id", "ats_provider") and value is not None:
                    setattr(existing, key, value)
            await self.session.flush()
            return existing
        return await self.create(company_id=company_id, **data)


class JobMatchRepository(BaseRepository[JobMatch]):
    model = JobMatch

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_by_user(
        self, user_id: UUID, min_score: float = 0, offset: int = 0, limit: int = 20
    ) -> list[JobMatch]:
        stmt = (
            select(JobMatch)
            .where(JobMatch.user_id == user_id, JobMatch.score >= min_score)
            .options(selectinload(JobMatch.job).selectinload(Job.company))
            .order_by(JobMatch.score.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_user(self, user_id: UUID, min_score: float = 0) -> int:
        stmt = select(JobMatch).where(JobMatch.user_id == user_id, JobMatch.score >= min_score)
        return await self.count(stmt)

    async def get_for_user_job(self, user_id: UUID, job_id: UUID) -> Optional[JobMatch]:
        stmt = select(JobMatch).where(JobMatch.user_id == user_id, JobMatch.job_id == job_id)
        return await self.get_one_or_none(stmt)

    async def upsert_match(
        self, user_id: UUID, job_id: UUID, score: float, explanation: dict, factors: dict
    ) -> JobMatch:
        existing = await self.get_for_user_job(user_id, job_id)
        if existing:
            existing.score = score
            existing.explanation = explanation
            existing.factors = factors
            await self.session.flush()
            return existing
        return await self.create(
            user_id=user_id,
            job_id=job_id,
            score=score,
            explanation=explanation,
            factors=factors,
        )
