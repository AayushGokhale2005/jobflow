
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Protocol

@dataclass
class JobDraft:
    external_id: str
    ats_provider: str
    title: str
    url: str
    company_name: str
    company_slug: str
    description: Optional[str] = None
    description_html: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    work_mode: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    technologies: List[str] = field(default_factory=list)
    required_skills: List[str] = field(default_factory=list)
    years_experience_min: Optional[float] = None
    visa_sponsorship: Optional[bool] = None
    posted_at: Optional[datetime] = None
    raw_payload: dict = field(default_factory=dict)
    careers_url: Optional[str] = None
    website: Optional[str] = None

class ATSConnector(Protocol):
    provider: str
    async def fetch_jobs(self, board_token: str, company_name: str) -> List[JobDraft]:
        ...
