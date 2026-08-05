
from datetime import datetime, timezone
from typing import List
import httpx
from app.integrations.ats.base import JobDraft

class LeverConnector:
    provider = "lever"

    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        url = f"https://api.lever.co/v0/postings/{board_token}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, params={"mode": "json"})
            if resp.status_code >= 400:
                return []
            data = resp.json()
        jobs: List[JobDraft] = []
        for item in data if isinstance(data, list) else []:
            cats = item.get("categories") or {}
            loc = cats.get("location")
            commitment = (cats.get("commitment") or "").lower()
            work_mode = "remote" if "remote" in commitment or (loc and "remote" in loc.lower()) else None
            posted = None
            if item.get("createdAt"):
                posted = datetime.fromtimestamp(item["createdAt"] / 1000, tz=timezone.utc)
            jobs.append(JobDraft(
                external_id=str(item.get("id")),
                ats_provider=self.provider,
                title=item.get("text") or "Untitled",
                url=item.get("hostedUrl") or item.get("applyUrl") or "",
                company_name=company_name,
                company_slug=board_token,
                description=item.get("descriptionPlain") or item.get("description"),
                description_html=item.get("description"),
                location=loc,
                work_mode=work_mode,
                posted_at=posted,
                raw_payload=item,
                careers_url=f"https://jobs.lever.co/{board_token}",
            ))
        return jobs
