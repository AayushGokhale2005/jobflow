
import uuid
from pathlib import Path
from typing import List, Optional
from fastapi import HTTPException, UploadFile
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings
from app.integrations.storage import get_storage
from app.models import Resume, ResumeVersion, Profile
from app.services.resume_parser import parse_resume_bytes

ALLOWED = {".pdf", ".docx"}
CONTENT_OK = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",
}

async def list_resumes(db: AsyncSession, user_id) -> List[Resume]:
    result = await db.execute(select(Resume).where(Resume.user_id == user_id).order_by(Resume.created_at.desc()))
    return list(result.scalars().all())

async def get_resume(db: AsyncSession, user_id, resume_id) -> Resume:
    result = await db.execute(select(Resume).where(Resume.id == resume_id, Resume.user_id == user_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(404, "Resume not found")
    return resume

async def upload_resume(db: AsyncSession, user_id, file: UploadFile, title: Optional[str] = None) -> Resume:
    settings = get_settings()
    filename = file.filename or "resume.pdf"
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(400, "Only PDF and DOCX resumes are allowed")
    data = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(400, f"File exceeds {settings.max_upload_size_mb}MB limit")
    content_type = file.content_type or "application/octet-stream"
    if content_type not in CONTENT_OK and ext not in ALLOWED:
        raise HTTPException(400, "Invalid content type")
    try:
        parsed, raw_text = parse_resume_bytes(data, content_type, filename)
    except Exception as exc:
        raise HTTPException(400, f"Failed to parse resume: {exc}") from exc

    key = f"resumes/{user_id}/{uuid.uuid4()}{ext}"
    storage = get_storage()
    await storage.save(key, data, content_type=content_type)

    existing = await list_resumes(db, user_id)
    is_default = len(existing) == 0
    resume = Resume(
        user_id=user_id,
        title=title or Path(filename).stem,
        original_filename=filename,
        storage_key=key,
        content_type=content_type,
        file_size_bytes=len(data),
        is_default=is_default,
        parsed_data=parsed,
        raw_text=raw_text,
    )
    db.add(resume)
    await db.flush()
    db.add(ResumeVersion(
        resume_id=resume.id,
        version_number=1,
        label="Initial upload",
        storage_key=key,
        parsed_data=parsed,
    ))
    if is_default:
        result = await db.execute(select(Profile).where(Profile.user_id == user_id))
        profile = result.scalar_one_or_none()
        if profile:
            profile.default_resume_id = resume.id
            if not profile.skills and parsed.get("skills"):
                profile.skills = parsed["skills"]
    await db.flush()
    await db.refresh(resume)
    return resume

async def update_resume(db: AsyncSession, user_id, resume_id, title: Optional[str] = None, is_default: Optional[bool] = None) -> Resume:
    resume = await get_resume(db, user_id, resume_id)
    if title is not None:
        resume.title = title
    if is_default:
        await db.execute(update(Resume).where(Resume.user_id == user_id).values(is_default=False))
        resume.is_default = True
        result = await db.execute(select(Profile).where(Profile.user_id == user_id))
        profile = result.scalar_one_or_none()
        if profile:
            profile.default_resume_id = resume.id
    await db.flush()
    await db.refresh(resume)
    return resume

async def delete_resume(db: AsyncSession, user_id, resume_id) -> None:
    resume = await get_resume(db, user_id, resume_id)
    storage = get_storage()
    try:
        await storage.delete(resume.storage_key)
    except Exception:
        pass
    await db.delete(resume)
    await db.flush()

async def load_resume_bytes(db: AsyncSession, user_id, resume_id) -> tuple[Resume, bytes]:
    resume = await get_resume(db, user_id, resume_id)
    data = await get_storage().load(resume.storage_key)
    return resume, data
