
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Query
from sqlalchemy import func, or_, select
from app.core.deps import CurrentUser, DbSession
from app.models import EmailMessage
from app.schemas.email import EmailRead, EmailUpdate, SyncResult
from app.services import gmail_service

router = APIRouter(prefix="/emails", tags=["emails"])

@router.get("", response_model=dict)
async def list_emails(
    user: CurrentUser, db: DbSession,
    q: Optional[str] = None, category: Optional[str] = None,
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), sort: str = "-received_at",
):
    stmt = select(EmailMessage).where(EmailMessage.user_id == user.id)
    count_stmt = select(func.count()).select_from(EmailMessage).where(EmailMessage.user_id == user.id)
    if category:
        stmt = stmt.where(EmailMessage.category == category)
        count_stmt = count_stmt.where(EmailMessage.category == category)
    if q:
        like = f"%{q}%"
        cond = or_(EmailMessage.subject.ilike(like), EmailMessage.snippet.ilike(like), EmailMessage.sender.ilike(like))
        stmt = stmt.where(cond)
        count_stmt = count_stmt.where(cond)
    total = (await db.execute(count_stmt)).scalar() or 0
    order = EmailMessage.received_at.desc() if sort.startswith("-") else EmailMessage.received_at.asc()
    items = list((await db.execute(stmt.order_by(order).offset((page - 1) * page_size).limit(page_size))).scalars().all())
    pages = max(1, (total + page_size - 1) // page_size)
    return {"items": items, "total": total, "page": page, "page_size": page_size, "pages": pages}

@router.get("/{email_id}", response_model=EmailRead)
async def get_email(email_id: UUID, user: CurrentUser, db: DbSession):
    from fastapi import HTTPException
    email = (await db.execute(select(EmailMessage).where(EmailMessage.id == email_id, EmailMessage.user_id == user.id))).scalar_one_or_none()
    if not email:
        raise HTTPException(404, "Email not found")
    return email

@router.patch("/{email_id}", response_model=EmailRead)
async def update_email(email_id: UUID, payload: EmailUpdate, user: CurrentUser, db: DbSession):
    from fastapi import HTTPException
    email = (await db.execute(select(EmailMessage).where(EmailMessage.id == email_id, EmailMessage.user_id == user.id))).scalar_one_or_none()
    if not email:
        raise HTTPException(404, "Email not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(email, k, v)
    await db.flush()
    return email

@router.post("/sync", response_model=SyncResult)
async def sync(user: CurrentUser, db: DbSession):
    synced = await gmail_service.sync_emails(db, user.id)
    return SyncResult(status="ok", synced=synced)
