
from uuid import UUID
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from app.core.config import get_settings
from app.core.deps import CurrentUser, DbSession
from app.core.security import create_oauth_state, verify_oauth_state
from app.services import gmail_service

router = APIRouter(prefix="/gmail", tags=["gmail"])

@router.get("/connect")
async def connect(user: CurrentUser):
    """Return Google authorization URL (frontend redirects with Bearer auth)."""
    try:
        state = create_oauth_state("gmail", subject=str(user.id))
        url = await gmail_service.connect_url(user.id, state=state)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    return {"authorization_url": url}

@router.get("/callback")
async def callback(code: str, state: str, db: DbSession):
    settings = get_settings()
    try:
        payload = verify_oauth_state(state, "gmail")
        user_id = UUID(payload["sub"])
        await gmail_service.handle_oauth_callback(db, user_id, code)
    except Exception as exc:
        raise HTTPException(400, f"Gmail OAuth failed: {exc}") from exc
    return RedirectResponse(f"{settings.frontend_url}/emails?gmail=connected")

@router.get("/status")
async def status(user: CurrentUser, db: DbSession):
    return await gmail_service.connection_status(db, user.id)
