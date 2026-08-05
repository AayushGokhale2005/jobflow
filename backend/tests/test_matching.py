
from types import SimpleNamespace
from app.services.matching_service import score_job

def test_score_prefers_overlapping_skills():
    profile = SimpleNamespace(
        preferred_role="Backend Engineer",
        preferred_countries=["US"],
        preferred_cities=["Remote"],
        work_modes=["remote"],
        years_of_experience=5,
        visa_sponsorship_required=False,
        skills=["python", "fastapi", "postgresql"],
    )
    resume = SimpleNamespace(parsed_data={"skills": ["python", "redis", "docker"]})
    job = SimpleNamespace(
        title="Senior Backend Engineer",
        country="US",
        city="Remote",
        location="Remote, US",
        work_mode="remote",
        required_skills=["python", "fastapi"],
        technologies=["postgresql", "redis"],
        years_experience_min=3,
        visa_sponsorship=True,
    )
    result = score_job(job, profile, resume)
    assert result["score"] >= 70
    assert "python" in result["explanation"]["skill_overlap"]
