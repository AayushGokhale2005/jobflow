
"""PostgreSQL full-text search with a vector-search abstraction for future upgrades."""
from typing import List, Optional, Protocol
from uuid import UUID
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Application, Company, CoverLetter, EmailMessage, Job
from app.schemas.search import SearchResponse, SearchResultItem

class SearchBackend(Protocol):
    async def search(self, db: AsyncSession, user_id: UUID, query: str, types: Optional[List[str]] = None) -> SearchResponse:
        ...

class PostgresFullTextSearch:
    async def search(self, db: AsyncSession, user_id: UUID, query: str, types: Optional[List[str]] = None) -> SearchResponse:
        q = query.strip()
        types = types or ["job", "company", "application", "email", "cover_letter"]
        results: List[SearchResultItem] = []
        like = f"%{q}%"

        if "job" in types:
            jobs = (await db.execute(
                select(Job).where(or_(Job.title.ilike(like), Job.description.ilike(like), Job.location.ilike(like))).limit(20)
            )).scalars().all()
            for j in jobs:
                results.append(SearchResultItem(
                    id=str(j.id), type="job", title=j.title,
                    subtitle=j.location, snippet=(j.description or "")[:180],
                    score=1.0, link=f"/jobs/{j.id}",
                ))

        if "company" in types:
            companies = (await db.execute(
                select(Company).where(or_(Company.name.ilike(like), Company.description.ilike(like))).limit(15)
            )).scalars().all()
            for c in companies:
                results.append(SearchResultItem(
                    id=str(c.id), type="company", title=c.name,
                    subtitle=c.headquarters_country, snippet=(c.description or "")[:180],
                    score=1.0, link=f"/jobs?q={c.name}",
                ))

        if "application" in types:
            apps = (await db.execute(
                select(Application).where(
                    Application.user_id == user_id,
                    or_(Application.company_name.ilike(like), Application.role.ilike(like), Application.notes.ilike(like)),
                ).limit(20)
            )).scalars().all()
            for a in apps:
                results.append(SearchResultItem(
                    id=str(a.id), type="application", title=f"{a.company_name} – {a.role}",
                    subtitle=a.status, snippet=(a.notes or "")[:180],
                    score=1.0, link=f"/applications/{a.id}",
                ))

        if "email" in types:
            emails = (await db.execute(
                select(EmailMessage).where(
                    EmailMessage.user_id == user_id,
                    or_(EmailMessage.subject.ilike(like), EmailMessage.snippet.ilike(like), EmailMessage.sender.ilike(like)),
                ).limit(20)
            )).scalars().all()
            for e in emails:
                results.append(SearchResultItem(
                    id=str(e.id), type="email", title=e.subject,
                    subtitle=e.sender, snippet=(e.snippet or "")[:180],
                    score=1.0, link="/emails",
                ))

        if "cover_letter" in types:
            letters = (await db.execute(
                select(CoverLetter).where(
                    CoverLetter.user_id == user_id,
                    or_(CoverLetter.company.ilike(like), CoverLetter.role.ilike(like), CoverLetter.markdown_content.ilike(like)),
                ).limit(15)
            )).scalars().all()
            for c in letters:
                results.append(SearchResultItem(
                    id=str(c.id), type="cover_letter", title=f"{c.role} @ {c.company}",
                    subtitle=c.status, snippet=c.markdown_content[:180],
                    score=1.0, link="/cover-letters",
                ))

        return SearchResponse(query=q, results=results, total=len(results))

# Future: swap implementation for pgvector / embeddings without changing callers
_search_backend: SearchBackend = PostgresFullTextSearch()

def get_search_backend() -> SearchBackend:
    return _search_backend

async def search(db: AsyncSession, user_id: UUID, query: str, types: Optional[List[str]] = None) -> SearchResponse:
    return await get_search_backend().search(db, user_id, query, types)
