
from typing import List
import httpx
from app.integrations.ats.base import JobDraft

class WorkableConnector:
    provider = "workable"

    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        url = f"https://apply.workable.com/api/v1/widget/accounts/{board_token}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url)
            if resp.status_code >= 400:
                return []
            data = resp.json()
        jobs: List[JobDraft] = []
        for item in data.get("jobs", []):
            loc = item.get("location") or {}
            location = loc.get("city") or loc.get("country") or item.get("locations")
            if isinstance(location, list):
                location = ", ".join(str(x) for x in location)
            jobs.append(JobDraft(
                external_id=str(item.get("shortcode") or item.get("id")),
                ats_provider=self.provider,
                title=item.get("title") or "Untitled",
                url=item.get("url") or "",
                company_name=company_name,
                company_slug=board_token,
                location=str(location) if location else None,
                country=loc.get("country") if isinstance(loc, dict) else None,
                city=loc.get("city") if isinstance(loc, dict) else None,
                work_mode="remote" if item.get("remote") else None,
                raw_payload=item,
                careers_url=f"https://apply.workable.com/{board_token}",
            ))
        return jobs
