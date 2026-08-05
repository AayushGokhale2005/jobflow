
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import base64
import httpx
from app.core.config import get_settings
from app.core.security import decrypt_token, encrypt_token

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/userinfo.email",
]

class GmailClient:
    def __init__(self, access_token: str, refresh_token: Optional[str] = None, token_expires_at: Optional[datetime] = None):
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.token_expires_at = token_expires_at
        self.settings = get_settings()

    @staticmethod
    def authorization_url(state: str) -> str:
        settings = get_settings()
        if not settings.google_client_id:
            raise RuntimeError("Google OAuth is not configured")
        from urllib.parse import urlencode
        params = {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.gmail_redirect_uri,
            "response_type": "code",
            "scope": " ".join(GMAIL_SCOPES),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
        return f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"

    @staticmethod
    async def exchange_code(code: str) -> Dict[str, Any]:
        settings = get_settings()
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.gmail_redirect_uri,
                    "grant_type": "authorization_code",
                },
            )
            resp.raise_for_status()
            return resp.json()

    async def ensure_fresh_token(self) -> str:
        if self.token_expires_at and self.token_expires_at > datetime.now(timezone.utc) + timedelta(minutes=2):
            return self.access_token
        if not self.refresh_token:
            return self.access_token
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": self.settings.google_client_id,
                    "client_secret": self.settings.google_client_secret,
                    "refresh_token": self.refresh_token,
                    "grant_type": "refresh_token",
                },
            )
            resp.raise_for_status()
            data = resp.json()
        self.access_token = data["access_token"]
        self.token_expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(data.get("expires_in", 3600)))
        return self.access_token

    async def list_messages(self, query: str = "newer_than:30d", max_results: int = 50) -> List[Dict[str, Any]]:
        token = await self.ensure_fresh_token()
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                headers={"Authorization": f"Bearer {token}"},
                params={"q": query, "maxResults": max_results},
            )
            if resp.status_code >= 400:
                return []
            return resp.json().get("messages", [])

    async def get_message(self, message_id: str) -> Dict[str, Any]:
        token = await self.ensure_fresh_token()
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{message_id}",
                headers={"Authorization": f"Bearer {token}"},
                params={"format": "full"},
            )
            resp.raise_for_status()
            return resp.json()

    async def get_profile_email(self) -> str:
        token = await self.ensure_fresh_token()
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                "https://gmail.googleapis.com/gmail/v1/users/me/profile",
                headers={"Authorization": f"Bearer {token}"},
            )
            resp.raise_for_status()
            return resp.json().get("emailAddress", "")

def decode_body(payload: Dict[str, Any]) -> tuple[str, str]:
    text, html = "", ""
    def walk(part: Dict[str, Any]):
        nonlocal text, html
        mime = part.get("mimeType", "")
        data = part.get("body", {}).get("data")
        if data:
            raw = base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore")
            if mime == "text/plain":
                text += raw
            elif mime == "text/html":
                html += raw
        for child in part.get("parts") or []:
            walk(child)
    walk(payload or {})
    return text, html

def header_value(payload: Dict[str, Any], name: str) -> str:
    for h in payload.get("headers") or []:
        if h.get("name", "").lower() == name.lower():
            return h.get("value") or ""
    return ""
