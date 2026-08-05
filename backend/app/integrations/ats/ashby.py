
from typing import List
import httpx
from app.integrations.ats.base import JobDraft

class AshbyConnector:
    provider = "ashby"

    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        url = f"https://api.ashbyhq.com/posting-api/job-board/{board_token}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url)
            if resp.status_code >= 400:
                return []
            data = resp.json()
        jobs: List[JobDraft] = []
        for item in data.get("jobs", []):
            loc = item.get("location")
            jobs.append(JobDraft(
                external_id=str(item.get("id") or item.get("jobUrl")),
                ats_provider=self.provider,
                title=item.get("title") or "Untitled",
                url=item.get("jobUrl") or "",
                company_name=company_name,
                company_slug=board_token,
                description=item.get("descriptionPlain") or item.get("descriptionHtml"),
                description_html=item.get("descriptionHtml"),
                location=loc,
                work_mode="remote" if item.get("isRemote") else None,
                raw_payload=item,
                careers_url=f"https://jobs.ashbyhq.com/{board_token}",
            ))
        return jobs
