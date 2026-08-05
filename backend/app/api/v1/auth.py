
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from app.core.config import get_settings
from app.core.deps import CurrentUser, DbSession
from app.core.enums import OAuthProvider
from app.core.security import create_oauth_state, verify_oauth_state
from app.integrations.oauth import google as google_oauth
from app.integrations.oauth import github as github_oauth
from app.schemas.auth import LoginRequest, RegisterRequest, RefreshRequest, TokenResponse, UserResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=TokenResponse)
async def register(payload: RegisterRequest, db: DbSession):
    return await auth_service.register_user(db, payload.email, payload.password, payload.full_name)

@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: DbSession):
    return await auth_service.login_user(db, payload.email, payload.password)

@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: DbSession):
    return await auth_service.refresh_tokens(db, payload.refresh_token)

@router.post("/logout")
async def logout():
    return {"message": "Logged out"}

@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser):
    return auth_service.to_user_response(user)

@router.get("/providers")
async def providers():
    """Which social logins are configured (no secrets exposed)."""
    settings = get_settings()
    return {
        "google": bool(settings.google_client_id and settings.google_client_secret),
        "github": bool(settings.github_client_id and settings.github_client_secret),
    }

@router.get("/google")
async def google_start():
    try:
        state = create_oauth_state("login")
        url = google_oauth.authorization_url(state=state)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    return RedirectResponse(url)

@router.get("/google/callback")
async def google_callback(code: str, db: DbSession, state: str = ""):
    settings = get_settings()
    try:
        verify_oauth_state(state, "login")
        data = await google_oauth.exchange_code(code)
    except Exception as exc:
        raise HTTPException(400, f"Google OAuth failed: {exc}") from exc
    userinfo = data["user"]
    tokens = data["tokens"]
    result = await auth_service.upsert_oauth_user(
        db, OAuthProvider.GOOGLE, userinfo.get("sub"),
        userinfo.get("email"), userinfo.get("name"), userinfo.get("picture"),
        tokens.get("access_token"), tokens.get("refresh_token"),
    )
    redirect = f"{settings.frontend_url}/callback?access_token={result.access_token}&refresh_token={result.refresh_token}"
    return RedirectResponse(redirect)

@router.get("/github")
async def github_start():
    try:
        url = github_oauth.authorization_url(state="login")
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    return RedirectResponse(url)

@router.get("/github/callback")
async def github_callback(code: str, db: DbSession):
    settings = get_settings()
    try:
        data = await github_oauth.exchange_code(code)
    except Exception as exc:
        raise HTTPException(400, f"GitHub OAuth failed: {exc}") from exc
    userinfo = data["user"]
    tokens = data["tokens"]
    result = await auth_service.upsert_oauth_user(
        db, OAuthProvider.GITHUB, str(userinfo.get("id")),
        userinfo.get("email"), userinfo.get("name") or userinfo.get("login"),
        userinfo.get("avatar_url"), tokens.get("access_token"), None,
    )
    redirect = f"{settings.frontend_url}/callback?access_token={result.access_token}&refresh_token={result.refresh_token}"
    return RedirectResponse(redirect)
