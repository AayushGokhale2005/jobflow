
import re
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.integrations.ats import DEFAULT_BOARDS, get_connectors
from app.integrations.ats.base import JobDraft
from app.models import Company, Job

def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "company"

async def upsert_company(db: AsyncSession, draft: JobDraft) -> Company:
    slug = draft.company_slug or slugify(draft.company_name)
    result = await db.execute(select(Company).where(Company.slug == slug))
    company = result.scalar_one_or_none()
    if not company:
        company = Company(
            name=draft.company_name,
            slug=slug,
            website=draft.website,
            careers_url=draft.careers_url,
            ats_provider=draft.ats_provider,
            ats_board_token=draft.company_slug,
        )
        db.add(company)
        await db.flush()
    else:
        company.careers_url = company.careers_url or draft.careers_url
        company.ats_provider = company.ats_provider or draft.ats_provider
        company.ats_board_token = company.ats_board_token or draft.company_slug
    return company

async def upsert_job(db: AsyncSession, company: Company, draft: JobDraft) -> Job:
    result = await db.execute(
        select(Job).where(Job.external_id == draft.external_id, Job.ats_provider == draft.ats_provider)
    )
    job = result.scalar_one_or_none()
    if not job:
        job = Job(company_id=company.id, external_id=draft.external_id, ats_provider=draft.ats_provider)
        db.add(job)
    job.title = draft.title
    job.description = draft.description
    job.description_html = draft.description_html
    job.url = draft.url or job.url or ""
    job.location = draft.location
    job.country = draft.country
    job.city = draft.city
    job.work_mode = draft.work_mode
    job.salary_min = draft.salary_min
    job.salary_max = draft.salary_max
    job.salary_currency = draft.salary_currency
    job.technologies = draft.technologies or []
    job.required_skills = draft.required_skills or []
    job.years_experience_min = draft.years_experience_min
    job.visa_sponsorship = draft.visa_sponsorship
    job.posted_at = draft.posted_at
    job.is_active = True
    job.raw_payload = draft.raw_payload or {}
    await db.flush()
    return job

async def discover_jobs(
    db: AsyncSession,
    boards: Optional[List[tuple]] = None,
) -> dict:
    connectors = get_connectors()
    boards = boards or DEFAULT_BOARDS
    created = 0
    updated = 0
    errors = []
    seen = set()
    for provider, token, company_name in boards:
        connector = connectors.get(provider)
        if not connector:
            continue
        try:
            drafts = await connector.fetch_jobs(token, company_name)
        except Exception as exc:
            errors.append({"provider": provider, "token": token, "error": str(exc)})
            continue
        for draft in drafts:
            key = (draft.ats_provider, draft.external_id)
            if key in seen or not draft.external_id:
                continue
            seen.add(key)
            company = await upsert_company(db, draft)
            result = await db.execute(
                select(Job.id).where(Job.external_id == draft.external_id, Job.ats_provider == draft.ats_provider)
            )
            exists = result.scalar_one_or_none()
            await upsert_job(db, company, draft)
            if exists:
                updated += 1
            else:
                created += 1
    return {"created": created, "updated": updated, "errors": errors, "fetched_unique": len(seen)}
