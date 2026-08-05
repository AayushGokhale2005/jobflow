
from typing import Optional
from uuid import UUID
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decrypt_token
from app.integrations.ai import OllamaCloudClient
from app.integrations.pdf import markdown_to_html, markdown_to_pdf
from app.integrations.storage import get_storage
from app.models import CoverLetter, Job, Resume, UserSettings
from app.schemas.cover_letter import CoverLetterGenerateRequest

async def _resolve_api_key(db: AsyncSession, user_id: UUID) -> tuple[str, str]:
    result = await db.execute(select(UserSettings).where(UserSettings.user_id == user_id))
    settings = result.scalar_one_or_none()
    from app.core.config import get_settings
    app_settings = get_settings()
    key = None
    model = app_settings.ollama_default_model
    if settings:
        model = settings.default_ai_model or model
        if settings.ollama_api_key_encrypted:
            key = decrypt_token(settings.ollama_api_key_encrypted)
    key = key or app_settings.ollama_cloud_api_key
    if not key:
        raise HTTPException(503, "Ollama Cloud API key not configured. Add it in Settings.")
    return key, model

async def generate_cover_letter(db: AsyncSession, user_id: UUID, payload: CoverLetterGenerateRequest) -> CoverLetter:
    key, model = await _resolve_api_key(db, user_id)
    resume_data = {}
    resume_text = ""
    if payload.resume_id:
        r = await db.execute(select(Resume).where(Resume.id == payload.resume_id, Resume.user_id == user_id))
        resume = r.scalar_one_or_none()
    else:
        r = await db.execute(select(Resume).where(Resume.user_id == user_id, Resume.is_default.is_(True)))
        resume = r.scalar_one_or_none()
        if not resume:
            r = await db.execute(select(Resume).where(Resume.user_id == user_id).limit(1))
            resume = r.scalar_one_or_none()
    if resume:
        resume_data = resume.parsed_data or {}
        resume_text = (resume.raw_text or "")[:4000]

    job_desc = payload.job_description or ""
    if payload.job_id and not job_desc:
        j = await db.execute(select(Job).where(Job.id == payload.job_id))
        job = j.scalar_one_or_none()
        if job:
            job_desc = (job.description or "")[:4000]

    projects = resume_data.get("projects") or []
    skills = resume_data.get("skills") or []
    prompt = f"""Write a concise, polished cover letter in Markdown for the role below.
Tone: {payload.tone}
Company: {payload.company}
Role: {payload.role}
Job description:
{job_desc or 'N/A'}

Candidate skills: {', '.join(skills[:30])}
Projects: {projects[:3]}
Resume excerpt:
{resume_text}

Extra notes: {payload.extra_notes or 'None'}

Requirements:
- Output Markdown only (no code fences)
- 3 short paragraphs max
- Specific to the company and role
- Do not invent employers or degrees not present in the resume
"""
    client = OllamaCloudClient(api_key=key, model=model)
    try:
        markdown_content = await client.chat([
            {"role": "system", "content": "You are an expert career coach who writes concise cover letters."},
            {"role": "user", "content": prompt},
        ], model=model)
    except Exception as exc:
        raise HTTPException(502, f"Ollama generation failed: {exc}") from exc

    html = markdown_to_html(markdown_content)
    letter = CoverLetter(
        user_id=user_id,
        application_id=payload.application_id,
        company=payload.company,
        role=payload.role,
        markdown_content=markdown_content.strip(),
        html_content=html,
        model_used=model,
        status="completed",
    )
    db.add(letter)
    await db.flush()
    # Generate PDF inline for reliability; Celery can refresh later
    try:
        _, pdf_bytes = markdown_to_pdf(letter.markdown_content, title=f"{letter.role} – {letter.company}")
        key_path = f"cover-letters/{user_id}/{letter.id}.pdf"
        await get_storage().save(key_path, pdf_bytes, content_type="application/pdf")
        letter.pdf_storage_key = key_path
    except Exception:
        letter.status = "completed"  # markdown ready even if PDF fails
    await db.flush()
    await db.refresh(letter)
    return letter

async def ensure_pdf(db: AsyncSession, letter: CoverLetter) -> CoverLetter:
    if letter.pdf_storage_key:
        return letter
    _, pdf_bytes = markdown_to_pdf(letter.markdown_content, title=f"{letter.role} – {letter.company}")
    key_path = f"cover-letters/{letter.user_id}/{letter.id}.pdf"
    await get_storage().save(key_path, pdf_bytes, content_type="application/pdf")
    letter.pdf_storage_key = key_path
    letter.html_content = letter.html_content or markdown_to_html(letter.markdown_content)
    await db.flush()
    return letter
