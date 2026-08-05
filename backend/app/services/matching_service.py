
from typing import Any, Dict, List, Optional, Set
from app.models import Job, Profile, Resume

def _norm(items: Optional[List[str]]) -> Set[str]:
    return {i.strip().lower() for i in (items or []) if i and i.strip()}

def score_job(job: Job, profile: Optional[Profile], resume: Optional[Resume] = None) -> Dict[str, Any]:
    resume_skills = _norm((resume.parsed_data or {}).get("skills") if resume else [])
    profile_skills = _norm(profile.skills if profile else [])
    user_skills = resume_skills | profile_skills
    job_skills = _norm(job.required_skills) | _norm(job.technologies)

    skill_overlap = sorted(user_skills & job_skills)
    skill_score = 0.0
    if job_skills:
        skill_score = 100.0 * len(skill_overlap) / max(1, len(job_skills))
    elif user_skills:
        skill_score = 50.0

    # Location
    location_score = 50.0
    preferred_countries = _norm(profile.preferred_countries if profile else [])
    preferred_cities = _norm(profile.preferred_cities if profile else [])
    job_country = (job.country or "").lower()
    job_city = (job.city or "").lower()
    job_loc = (job.location or "").lower()
    if job.work_mode == "remote" or "remote" in job_loc:
        location_score = 95.0 if (not preferred_countries or "remote" in preferred_cities or True) else 80.0
        if preferred_countries and job_country and job_country not in preferred_countries:
            location_score = 70.0
    elif preferred_countries and job_country in preferred_countries:
        location_score = 90.0
        if preferred_cities and any(c in job_loc or c == job_city for c in preferred_cities):
            location_score = 100.0
    elif preferred_countries and job_country and job_country not in preferred_countries:
        location_score = 25.0

    # Experience
    experience_score = 70.0
    years = profile.years_of_experience if profile else None
    req = job.years_experience_min
    if years is not None and req is not None:
        if years >= req:
            experience_score = 100.0 if years <= req + 4 else 85.0
        else:
            experience_score = max(20.0, 100.0 - (req - years) * 20)

    # Tech stack already partly in skills; boost technologies specifically
    tech_score = skill_score
    job_tech = _norm(job.technologies)
    if job_tech:
        tech_score = 100.0 * len(user_skills & job_tech) / max(1, len(job_tech))

    # Preferred role
    role_score = 55.0
    preferred_role = (profile.preferred_role or "").lower() if profile else ""
    title = (job.title or "").lower()
    if preferred_role:
        tokens = [t for t in re_split(preferred_role) if len(t) > 2]
        hits = sum(1 for t in tokens if t in title)
        role_score = min(100.0, 40.0 + hits * 25.0)

    # Work mode preference
    work_mode_score = 60.0
    modes = set(profile.work_modes or []) if profile else set()
    if not modes:
        work_mode_score = 70.0
    elif job.work_mode and job.work_mode in modes:
        work_mode_score = 100.0
    elif job.work_mode:
        work_mode_score = 35.0

    # Visa
    visa_score = 80.0
    if profile and profile.visa_sponsorship_required:
        if job.visa_sponsorship is True:
            visa_score = 100.0
        elif job.visa_sponsorship is False:
            visa_score = 10.0
        else:
            visa_score = 45.0

    weights = {
        "skills": 0.30,
        "tech_stack": 0.15,
        "location": 0.15,
        "experience": 0.15,
        "preferred_role": 0.15,
        "visa": 0.10,
    }
    factors = {
        "skills": round(skill_score, 1),
        "tech_stack": round(tech_score, 1),
        "location": round(location_score, 1),
        "experience": round(experience_score, 1),
        "preferred_role": round(role_score, 1),
        "work_mode": round(work_mode_score, 1),
        "visa": round(visa_score, 1),
    }
    # Blend work_mode lightly into location for final score
    total = (
        factors["skills"] * weights["skills"]
        + factors["tech_stack"] * weights["tech_stack"]
        + ((factors["location"] * 0.7 + factors["work_mode"] * 0.3)) * weights["location"]
        + factors["experience"] * weights["experience"]
        + factors["preferred_role"] * weights["preferred_role"]
        + factors["visa"] * weights["visa"]
    )
    total = max(0.0, min(100.0, round(total, 1)))

    strengths, gaps = [], []
    if skill_overlap:
        strengths.append(f"Overlapping skills: {', '.join(skill_overlap[:8])}")
    else:
        gaps.append("Limited skill overlap with the posting")
    if factors["location"] >= 80:
        strengths.append("Strong location / remote fit")
    elif factors["location"] < 40:
        gaps.append("Location may not match preferences")
    if factors["visa"] < 40:
        gaps.append("Visa sponsorship appears unavailable")
    if factors["preferred_role"] >= 75:
        strengths.append("Title aligns with preferred role")
    elif preferred_role:
        gaps.append("Title differs from preferred role")

    return {
        "score": total,
        "factors": factors,
        "explanation": {
            "summary": f"Compatibility score {total:.0f}/100 based on skills, location, experience, role, and visa fit.",
            "strengths": strengths,
            "gaps": gaps,
            "skill_overlap": skill_overlap,
        },
    }

def re_split(text: str) -> List[str]:
    import re
    return [t for t in re.split(r"[^a-z0-9+#.]+", text.lower()) if t]
