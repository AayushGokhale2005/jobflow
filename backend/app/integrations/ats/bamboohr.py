
from typing import List
import httpx
from app.integrations.ats.base import JobDraft

class BambooHRConnector:
    provider = "bamboohr"

    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        # Public careers JSON feed when enabled by the company
        url = f"https://{board_token}.bamboohr.com/careers/list"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url)
            if resp.status_code >= 400:
                return []
            data = resp.json()
        jobs: List[JobDraft] = []
        for item in data.get("result", []) if isinstance(data, dict) else []:
            jid = str(item.get("id") or item.get("jobOpeningId") or "")
            jobs.append(JobDraft(
                external_id=jid,
                ats_provider=self.provider,
                title=item.get("jobOpeningName") or item.get("title") or "Untitled",
                url=f"https://{board_token}.bamboohr.com/careers/{jid}",
                company_name=company_name,
                company_slug=board_token,
                location=item.get("locationLabel") or item.get("location"),
                department=None,
                raw_payload=item,
                careers_url=f"https://{board_token}.bamboohr.com/careers",
            ) if False else JobDraft(
                external_id=jid or "unknown",
                ats_provider=self.provider,
                title=item.get("jobOpeningName") or item.get("title") or "Untitled",
                url=f"https://{board_token}.bamboohr.com/careers/{jid}",
                company_name=company_name,
                company_slug=board_token,
                location=item.get("locationLabel") or item.get("location"),
                raw_payload=item,
                careers_url=f"https://{board_token}.bamboohr.com/careers",
            ))
        return jobs
