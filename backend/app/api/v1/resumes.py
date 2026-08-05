
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import Response
from app.core.deps import CurrentUser, DbSession
from app.schemas.resume import ResumeRead, ResumeUpdate
from app.services import resume_service

router = APIRouter(prefix="/resumes", tags=["resumes"])

@router.get("", response_model=List[ResumeRead])
async def list_resumes(user: CurrentUser, db: DbSession):
    return await resume_service.list_resumes(db, user.id)

@router.post("", response_model=ResumeRead, status_code=201)
async def upload_resume(
    user: CurrentUser, db: DbSession,
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
):
    return await resume_service.upload_resume(db, user.id, file, title)

@router.get("/{resume_id}", response_model=ResumeRead)
async def get_resume(resume_id: UUID, user: CurrentUser, db: DbSession):
    return await resume_service.get_resume(db, user.id, resume_id)

@router.patch("/{resume_id}", response_model=ResumeRead)
async def update_resume(resume_id: UUID, payload: ResumeUpdate, user: CurrentUser, db: DbSession):
    return await resume_service.update_resume(db, user.id, resume_id, payload.title, payload.is_default)

@router.delete("/{resume_id}", status_code=204)
async def delete_resume(resume_id: UUID, user: CurrentUser, db: DbSession):
    await resume_service.delete_resume(db, user.id, resume_id)

@router.get("/{resume_id}/download")
async def download_resume(resume_id: UUID, user: CurrentUser, db: DbSession):
    resume, data = await resume_service.load_resume_bytes(db, user.id, resume_id)
    return Response(content=data, media_type=resume.content_type, headers={
        "Content-Disposition": f'attachment; filename="{resume.original_filename}"'
    })
