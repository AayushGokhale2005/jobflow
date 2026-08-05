
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, Field

class CompanyRead(BaseModel):
    id: UUID
    name: str
    slug: str
    website: Optional[str] = None
    careers_url: Optional[str] = None
    ats_provider: Optional[str] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None
    headquarters_country: Optional[str] = None
    headquarters_city: Optional[str] = None
    model_config = {"from_attributes": True}

class JobMatchRead(BaseModel):
    id: UUID
    user_id: UUID
    job_id: UUID
    score: float
    explanation: Dict[str, Any] = {}
    factors: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class JobRead(BaseModel):
    id: UUID
    company_id: UUID
    company: Optional[CompanyRead] = None
    external_id: str
    ats_provider: str
    title: str
    description: Optional[str] = None
    description_html: Optional[str] = None
    url: str
    location: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    work_mode: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    technologies: List[str] = []
    required_skills: List[str] = []
    years_experience_min: Optional[float] = None
    visa_sponsorship: Optional[bool] = None
    posted_at: Optional[datetime] = None
    is_active: bool = True
    match_score: Optional[float] = None
    match: Optional[JobMatchRead] = None
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class JobFilter(BaseModel):
    q: Optional[str] = None
    country: Optional[str] = None
    role: Optional[str] = None
    work_mode: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    posted_after: Optional[datetime] = None
    page: int = 1
    page_size: int = 20
    sort: Optional[str] = "match"
