
from datetime import date, datetime, timedelta, timezone
from collections import Counter, defaultdict
from typing import Any, Dict, List
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.enums import ApplicationStatus
from app.models import Application, EmailMessage, Job, AnalyticsSnapshot
from app.schemas.analytics import AnalyticsOverview, DashboardStats

async def dashboard_stats(db: AsyncSession, user_id: UUID) -> DashboardStats:
    result = await db.execute(select(Application).where(Application.user_id == user_id))
    apps = list(result.scalars().all())
    today = date.today()
    total = len(apps)
    today_count = sum(1 for a in apps if a.applied_at == today or (a.created_at and a.created_at.date() == today))
    interviews = sum(1 for a in apps if a.status == ApplicationStatus.INTERVIEW.value)
    assessments = sum(1 for a in apps if a.status == ApplicationStatus.ONLINE_ASSESSMENT.value)
    rejections = sum(1 for a in apps if a.status == ApplicationStatus.REJECTED.value)
    pending = sum(1 for a in apps if a.status in {ApplicationStatus.PENDING.value, ApplicationStatus.APPLIED.value, ApplicationStatus.DRAFT.value})
    offers = sum(1 for a in apps if a.status in {ApplicationStatus.OFFER.value, ApplicationStatus.ACCEPTED.value})
    responded = sum(1 for a in apps if a.status not in {ApplicationStatus.DRAFT.value, ApplicationStatus.PENDING.value, ApplicationStatus.APPLIED.value})
    response_rate = (100.0 * responded / total) if total else None
    return DashboardStats(
        total_applications=total,
        applications_today=today_count,
        interviews=interviews,
        online_assessments=assessments,
        rejections=rejections,
        pending=pending,
        offers=offers,
        response_rate=response_rate,
    )

async def analytics_overview(db: AsyncSession, user_id: UUID) -> AnalyticsOverview:
    stats = await dashboard_stats(db, user_id)
    result = await db.execute(select(Application).where(Application.user_id == user_id))
    apps = list(result.scalars().all())

    by_day: Dict[str, int] = defaultdict(int)
    for a in apps:
        d = a.applied_at or (a.created_at.date() if a.created_at else None)
        if d:
            by_day[d.isoformat()] += 1
    # last 12 weeks of zeros filled
    days = []
    for i in range(83, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        days.append({"date": d, "count": by_day.get(d, 0)})

    status_counts = Counter(a.status for a in apps)
    status_breakdown = [{"status": k, "count": v} for k, v in status_counts.items()]
    company_counts = Counter(a.company_name for a in apps)
    top_companies = [{"company": k, "count": v} for k, v in company_counts.most_common(10)]
    country_counts = Counter(a.country for a in apps if a.country)
    top_countries = [{"country": k, "count": v} for k, v in country_counts.most_common(10)]

    funnel_order = ["applied", "screening", "online_assessment", "interview", "offer", "accepted"]
    conversion_funnel = []
    for stage in funnel_order:
        # count apps that reached at least this stage (simplified via current status rank)
        conversion_funnel.append({"stage": stage, "count": status_counts.get(stage, 0)})

    email_result = await db.execute(select(EmailMessage).where(EmailMessage.user_id == user_id))
    emails = list(email_result.scalars().all())
    email_by_day: Dict[str, int] = defaultdict(int)
    for e in emails:
        email_by_day[e.received_at.date().isoformat()] += 1
    email_activity = [{"date": k, "count": v} for k, v in sorted(email_by_day.items())[-30:]]

    # tech from linked jobs is optional; approximate via notes empty
    top_technologies: List[Dict[str, Any]] = []
    job_ids = [a.job_id for a in apps if a.job_id]
    if job_ids:
        jobs = (await db.execute(select(Job).where(Job.id.in_(job_ids)))).scalars().all()
        tech = Counter(t for j in jobs for t in (j.technologies or []))
        top_technologies = [{"technology": k, "count": v} for k, v in tech.most_common(15)]

    rejection_stages = [{"stage": "rejected", "count": status_counts.get("rejected", 0)}]
    success_by_resume = []
    resume_counter = Counter()
    resume_success = Counter()
    for a in apps:
        if a.resume_id:
            resume_counter[str(a.resume_id)] += 1
            if a.status in {"offer", "accepted"}:
                resume_success[str(a.resume_id)] += 1
    for rid, count in resume_counter.items():
        success_by_resume.append({
            "resume_id": rid,
            "applications": count,
            "offers": resume_success[rid],
            "success_rate": round(100.0 * resume_success[rid] / count, 1),
        })

    return AnalyticsOverview(
        stats=stats,
        applications_over_time=days,
        status_breakdown=status_breakdown,
        top_companies=top_companies,
        match_score_distribution=[],
        email_activity=email_activity,
        conversion_funnel=conversion_funnel,
        top_countries=top_countries,
        top_technologies=top_technologies,
        rejection_stages=rejection_stages,
        success_by_resume=success_by_resume,
    )

async def refresh_analytics_snapshot(db: AsyncSession, user_id: UUID) -> AnalyticsSnapshot:
    overview = await analytics_overview(db, user_id)
    today = date.today()
    result = await db.execute(
        select(AnalyticsSnapshot).where(AnalyticsSnapshot.user_id == user_id, AnalyticsSnapshot.snapshot_date == today)
    )
    snap = result.scalar_one_or_none()
    metrics = overview.model_dump()
    if not snap:
        snap = AnalyticsSnapshot(user_id=user_id, snapshot_date=today, metrics=metrics)
        db.add(snap)
    else:
        snap.metrics = metrics
    await db.flush()
    return snap
