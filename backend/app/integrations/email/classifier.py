
import re
from typing import Tuple
from app.core.enums import EmailCategory

RULES = [
    (EmailCategory.OFFER, [r"offer", r"compensation package", r"pleased to offer", r"job offer"]),
    (EmailCategory.REJECTION, [r"unfortunately", r"not moving forward", r"other candidates", r"reject"]),
    (EmailCategory.INTERVIEW, [r"interview", r"schedule a call", r"meet with", r"calendar invite"]),
    (EmailCategory.ASSESSMENT, [r"online assessment", r"coding challenge", r"hackerrank", r"codility", r"take-home"]),
    (EmailCategory.CONFIRMATION, [r"application (has been )?received", r"thanks for applying", r"we received your application", r"confirmation"]),
]

def classify_email(subject: str, body: str) -> Tuple[str, float]:
    text = f"{subject or ''}\n{body or ''}".lower()
    for category, patterns in RULES:
        hits = sum(1 for p in patterns if re.search(p, text, re.I))
        if hits:
            confidence = min(0.95, 0.55 + 0.15 * hits)
            return category.value, confidence
    return EmailCategory.UNCLASSIFIED.value, 0.2
