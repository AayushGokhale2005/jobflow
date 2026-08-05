
from datetime import datetime, timezone
from typing import List
import httpx
from app.integrations.ats.base import JobDraft

class GreenhouseConnector:
    provider = "greenhouse"

    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, params={"content": "true"})
            if resp.status_code >= 400:
                return []
            data = resp.json()
        jobs: List[JobDraft] = []
        for item in data.get("jobs", []):
            loc = (item.get("location") or {}).get("name")
            posted = None
            if item.get("updated_at"):
                try:
                    posted = datetime.fromisoformat(item["updated_at"].replace("Z", "+00:00"))
                except ValueError:
                    posted = datetime.now(timezone.utc)
            work_mode = None
            if loc and "remote" in loc.lower():
                work_mode = "remote"
            jobs.append(JobDraft(
                external_id=str(item.get("id")),
                ats_provider=self.provider,
                title=item.get("title") or "Untitled",
                url=item.get("absolute_url") or f"https://boards.greenhouse.io/{board_token}/jobs/{item.get('id')}",
                company_name=company_name,
                company_slug=board_token,
                description=item.get("content"),
                description_html=item.get("content"),
                location=loc,
                work_mode=work_mode,
                posted_at=posted,
                raw_payload=item,
                careers_url=f"https://boards.greenhouse.io/{board_token}",
            ))
        return jobs
