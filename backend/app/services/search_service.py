
"""PostgreSQL search with title-first ranking (vector-ready abstraction)."""
from __future__ import annotations

import html
import re
from typing import List, Optional, Protocol
from uuid import UUID
from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from app.models import Application, Company, CoverLetter, EmailMessage, Job
from app.schemas.search import SearchResponse, SearchResultItem

_TAG_RE = re.compile(r"<[^>]+>")


def _plain(text: Optional[str], limit: int = 180) -> Optional[str]:
    if not text:
        return None
    cleaned = html.unescape(text)
    cleaned = _TAG_RE.sub(" ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:limit] if cleaned else None


class SearchBackend(Protocol):
    async def search(self, db: AsyncSession, user_id: UUID, query: str, types: Optional[List[str]] = None) -> SearchResponse:
        ...


class PostgresFullTextSearch:
    async def search(self, db: AsyncSession, user_id: UUID, query: str, types: Optional[List[str]] = None) -> SearchResponse:
        q = query.strip()
        if not q:
            return SearchResponse(query=q, results=[], total=0)
        # Default to jobs — this is what users expect from "search for jobs"
        types = types or ["job", "company", "application", "email", "cover_letter"]
        results: List[SearchResultItem] = []
        like = f"%{q}%"
        prefix = f"{q}%"

        if "job" in types:
            title_rank = case(
                (Job.title.ilike(prefix), 5.0),
                (Job.title.ilike(like), 4.0),
                (Company.name.ilike(like), 3.0),
                (Job.location.ilike(like), 2.0),
                else_=1.0,
            )
            job_conds = [
                Job.title.ilike(like),
                Company.name.ilike(like),
                Job.location.ilike(like),
                Job.city.ilike(like),
                Job.country.ilike(like),
            ]
            if len(q) >= 4:
                job_conds.append(Job.description.ilike(like))
            jobs = (
                await db.execute(
                    select(Job, title_rank.label("rank"))
                    .join(Company, Company.id == Job.company_id)
                    .options(joinedload(Job.company))
                    .where(Job.is_active.is_(True), or_(*job_conds))
                    .order_by(title_rank.desc(), Job.posted_at.desc().nullslast())
                    .limit(40)
                )
            ).all()
            for j, rank in jobs:
                company_name = j.company.name if j.company else None
                results.append(
                    SearchResultItem(
                        id=str(j.id),
                        type="job",
                        title=j.title,
                        subtitle=" · ".join(p for p in (company_name, j.location) if p) or None,
                        snippet=_plain(j.description),
                        score=float(rank),
                        link=f"/jobs/{j.id}",
                        metadata={
                            "company": company_name,
                            "url": j.url,
                            "location": j.location,
                            "work_mode": j.work_mode,
                        },
                    )
                )

        if "company" in types:
            companies = (
                await db.execute(
                    select(Company)
                    .where(or_(Company.name.ilike(like), Company.description.ilike(like)))
                    .limit(15)
                )
            ).scalars().all()
            for c in companies:
                results.append(
                    SearchResultItem(
                        id=str(c.id),
                        type="company",
                        title=c.name,
                        subtitle=c.headquarters_country,
                        snippet=_plain(c.description),
                        score=2.0,
                        link=f"/jobs?q={c.name}",
                    )
                )

        if "application" in types:
            apps = (
                await db.execute(
                    select(Application)
                    .where(
                        Application.user_id == user_id,
                        or_(
                            Application.company_name.ilike(like),
                            Application.role.ilike(like),
                            Application.notes.ilike(like),
                        ),
                    )
                    .limit(20)
                )
            ).scalars().all()
            for a in apps:
                results.append(
                    SearchResultItem(
                        id=str(a.id),
                        type="application",
                        title=f"{a.company_name} – {a.role}",
                        subtitle=a.status,
                        snippet=_plain(a.notes),
                        score=1.5,
                        link=f"/applications/{a.id}",
                    )
                )

        if "email" in types:
            emails = (
                await db.execute(
                    select(EmailMessage)
                    .where(
                        EmailMessage.user_id == user_id,
                        or_(
                            EmailMessage.subject.ilike(like),
                            EmailMessage.snippet.ilike(like),
                            EmailMessage.sender.ilike(like),
                        ),
                    )
                    .limit(20)
                )
            ).scalars().all()
            for e in emails:
                results.append(
                    SearchResultItem(
                        id=str(e.id),
                        type="email",
                        title=e.subject,
                        subtitle=e.sender,
                        snippet=_plain(e.snippet),
                        score=1.0,
                        link="/emails",
                    )
                )

        if "cover_letter" in types:
            letters = (
                await db.execute(
                    select(CoverLetter)
                    .where(
                        CoverLetter.user_id == user_id,
                        or_(
                            CoverLetter.company.ilike(like),
                            CoverLetter.role.ilike(like),
                            CoverLetter.markdown_content.ilike(like),
                        ),
                    )
                    .limit(15)
                )
            ).scalars().all()
            for c in letters:
                results.append(
                    SearchResultItem(
                        id=str(c.id),
                        type="cover_letter",
                        title=f"{c.role} @ {c.company}",
                        subtitle=c.status,
                        snippet=_plain(c.markdown_content),
                        score=1.0,
                        link="/cover-letters",
                    )
                )

        results.sort(key=lambda r: r.score, reverse=True)
        return SearchResponse(query=q, results=results, total=len(results))


_search_backend: SearchBackend = PostgresFullTextSearch()


def get_search_backend() -> SearchBackend:
    return _search_backend


async def search(db: AsyncSession, user_id: UUID, query: str, types: Optional[List[str]] = None) -> SearchResponse:
    return await get_search_backend().search(db, user_id, query, types)
