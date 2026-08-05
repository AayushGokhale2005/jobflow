
from typing import Dict, List, Tuple
from app.integrations.ats.base import ATSConnector, JobDraft
from app.integrations.ats.greenhouse import GreenhouseConnector
from app.integrations.ats.lever import LeverConnector
from app.integrations.ats.ashby import AshbyConnector
from app.integrations.ats.smartrecruiters import SmartRecruitersConnector
from app.integrations.ats.bamboohr import BambooHRConnector
from app.integrations.ats.workable import WorkableConnector

# Default public boards to seed discovery in development
DEFAULT_BOARDS: List[Tuple[str, str, str]] = [
    ("greenhouse", "airbnb", "Airbnb"),
    ("greenhouse", "stripe", "Stripe"),
    ("lever", "netflix", "Netflix"),
    ("ashby", "linear", "Linear"),
]

def get_connectors() -> Dict[str, ATSConnector]:
    return {
        "greenhouse": GreenhouseConnector(),
        "lever": LeverConnector(),
        "ashby": AshbyConnector(),
        "smartrecruiters": SmartRecruitersConnector(),
        "bamboohr": BambooHRConnector(),
        "workable": WorkableConnector(),
    }
