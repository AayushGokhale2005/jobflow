
from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field, HttpUrl

class ProfileRead(BaseModel):
    id: UUID
    user_id: UUID
    preferred_role: Optional[str] = None
    preferred_countries: List[str] = []
    preferred_cities: List[str] = []
    work_modes: List[str] = []
    expected_salary_min: Optional[int] = None
    expected_salary_max: Optional[int] = None
    salary_currency: str = "USD"
    years_of_experience: Optional[float] = None
    visa_sponsorship_required: bool = False
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    default_resume_id: Optional[UUID] = None
    bio: Optional[str] = None
    skills: List[str] = []
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class ProfileUpdate(BaseModel):
    preferred_role: Optional[str] = None
    preferred_countries: Optional[List[str]] = None
    preferred_cities: Optional[List[str]] = None
    work_modes: Optional[List[str]] = None
    expected_salary_min: Optional[int] = None
    expected_salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    years_of_experience: Optional[float] = None
    visa_sponsorship_required: Optional[bool] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    default_resume_id: Optional[UUID] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None
    full_name: Optional[str] = None
