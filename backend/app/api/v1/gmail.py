
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse
from app.core.config import get_settings
from app.core.deps import CurrentUser, DbSession
from app.services import gmail_service

router = APIRouter(prefix="/gmail", tags=["gmail"])

@router.get("/connect")
async def connect(user: CurrentUser):
    try:
        url = await gmail_service.connect_url(user.id)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    return RedirectResponse(url)

@router.get("/callback")
async def callback(code: str, state: str, db: DbSession):
    settings = get_settings()
    from uuid import UUID
    try:
        user_id = UUID(state)
        await gmail_service.handle_oauth_callback(db, user_id, code)
    except Exception as exc:
        raise HTTPException(400, f"Gmail OAuth failed: {exc}") from exc
    return RedirectResponse(f"{settings.frontend_url}/emails?gmail=connected")
