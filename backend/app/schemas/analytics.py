
from typing import Any, Dict, List, Optional
from pydantic import BaseModel

class DashboardStats(BaseModel):
    total_applications: int = 0
    applications_today: int = 0
    interviews: int = 0
    online_assessments: int = 0
    rejections: int = 0
    pending: int = 0
    offers: int = 0
    response_rate: Optional[float] = None

class AnalyticsOverview(BaseModel):
    stats: DashboardStats
    applications_over_time: List[Dict[str, Any]] = []
    status_breakdown: List[Dict[str, Any]] = []
    top_companies: List[Dict[str, Any]] = []
    match_score_distribution: List[Dict[str, Any]] = []
    email_activity: List[Dict[str, Any]] = []
    conversion_funnel: List[Dict[str, Any]] = []
    top_countries: List[Dict[str, Any]] = []
    top_technologies: List[Dict[str, Any]] = []
    rejection_stages: List[Dict[str, Any]] = []
    success_by_resume: List[Dict[str, Any]] = []
