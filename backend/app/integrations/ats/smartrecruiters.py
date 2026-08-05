
from typing import List
import httpx
from app.integrations.ats.base import JobDraft

class SmartRecruitersConnector:
    provider = "smartrecruiters"

    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        url = f"https://api.smartrecruiters.com/v1/companies/{board_token}/postings"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url)
            if resp.status_code >= 400:
                return []
            data = resp.json()
        jobs: List[JobDraft] = []
        for item in data.get("content", []):
            loc = (item.get("location") or {})
            location = ", ".join(filter(None, [loc.get("city"), loc.get("region"), loc.get("country")]))
            jobs.append(JobDraft(
                external_id=str(item.get("id")),
                ats_provider=self.provider,
                title=item.get("name") or "Untitled",
                url=item.get("applyUrl") or item.get("ref") or "",
                company_name=company_name,
                company_slug=board_token,
                location=location or None,
                country=loc.get("country"),
                city=loc.get("city"),
                raw_payload=item,
                careers_url=f"https://jobs.smartrecruiters.com/{board_token}",
            ))
        return jobs
