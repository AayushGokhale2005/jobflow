
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Query
from fastapi.responses import Response
from sqlalchemy import func, select
from app.core.deps import CurrentUser, DbSession
from app.integrations.storage import get_storage
from app.models import CoverLetter
from app.schemas.cover_letter import CoverLetterGenerateRequest, CoverLetterRead, CoverLetterUpdate
from app.services import cover_letter_service
from app.integrations.pdf import markdown_to_html

router = APIRouter(prefix="/cover-letters", tags=["cover-letters"])

@router.get("", response_model=dict)
async def list_letters(user: CurrentUser, db: DbSession, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    total = (await db.execute(select(func.count()).select_from(CoverLetter).where(CoverLetter.user_id == user.id))).scalar() or 0
    items = list((await db.execute(
        select(CoverLetter).where(CoverLetter.user_id == user.id)
        .order_by(CoverLetter.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )).scalars().all())
    pages = max(1, (total + page_size - 1) // page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size, "pages": pages}

@router.post("/generate", response_model=CoverLetterRead, status_code=201)
async def generate(payload: CoverLetterGenerateRequest, user: CurrentUser, db: DbSession):
    return await cover_letter_service.generate_cover_letter(db, user.id, payload)

@router.get("/{letter_id}", response_model=CoverLetterRead)
async def get_letter(letter_id: UUID, user: CurrentUser, db: DbSession):
    from fastapi import HTTPException
    letter = (await db.execute(select(CoverLetter).where(CoverLetter.id == letter_id, CoverLetter.user_id == user.id))).scalar_one_or_none()
    if not letter:
        raise HTTPException(404, "Cover letter not found")
    return letter

@router.patch("/{letter_id}", response_model=CoverLetterRead)
async def update_letter(letter_id: UUID, payload: CoverLetterUpdate, user: CurrentUser, db: DbSession):
    from fastapi import HTTPException
    letter = (await db.execute(select(CoverLetter).where(CoverLetter.id == letter_id, CoverLetter.user_id == user.id))).scalar_one_or_none()
    if not letter:
        raise HTTPException(404, "Cover letter not found")
    letter.markdown_content = payload.markdown_content
    letter.html_content = markdown_to_html(payload.markdown_content)
    letter.pdf_storage_key = None
    await db.flush()
    letter = await cover_letter_service.ensure_pdf(db, letter)
    return letter

@router.delete("/{letter_id}", status_code=204)
async def delete_letter(letter_id: UUID, user: CurrentUser, db: DbSession):
    from fastapi import HTTPException
    letter = (await db.execute(select(CoverLetter).where(CoverLetter.id == letter_id, CoverLetter.user_id == user.id))).scalar_one_or_none()
    if not letter:
        raise HTTPException(404, "Cover letter not found")
    await db.delete(letter)

@router.get("/{letter_id}/pdf")
async def download_pdf(letter_id: UUID, user: CurrentUser, db: DbSession):
    from fastapi import HTTPException
    letter = (await db.execute(select(CoverLetter).where(CoverLetter.id == letter_id, CoverLetter.user_id == user.id))).scalar_one_or_none()
    if not letter:
        raise HTTPException(404, "Cover letter not found")
    letter = await cover_letter_service.ensure_pdf(db, letter)
    if not letter.pdf_storage_key:
        raise HTTPException(500, "PDF generation failed")
    data = await get_storage().load(letter.pdf_storage_key)
    return Response(content=data, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="cover-letter-{letter.company}.pdf"'
    })
