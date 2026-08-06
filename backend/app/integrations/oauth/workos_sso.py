"""WorkOS SSO (standalone API) — Google OAuth and enterprise IdPs."""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, Optional

from workos import WorkOSClient

from app.core.config import get_settings


@lru_cache
def get_workos_client() -> WorkOSClient:
    settings = get_settings()
    if not settings.workos_api_key or not settings.workos_client_id:
        raise RuntimeError("WorkOS SSO is not configured")
    return WorkOSClient(
        api_key=settings.workos_api_key,
        client_id=settings.workos_client_id,
    )


def is_configured() -> bool:
    settings = get_settings()
    return bool(settings.workos_api_key and settings.workos_client_id)


def authorization_url(
    *,
    provider: str = "GoogleOAuth",
    state: Optional[str] = None,
    organization_id: Optional[str] = None,
    connection_id: Optional[str] = None,
) -> str:
    settings = get_settings()
    client = get_workos_client()
    kwargs: Dict[str, Any] = {
        "redirect_uri": settings.workos_redirect_uri,
        "client_id": settings.workos_client_id,
    }
    if state:
        kwargs["state"] = state
    if organization_id:
        kwargs["organization"] = organization_id
    elif connection_id:
        kwargs["connection"] = connection_id
    else:
        kwargs["provider"] = provider
    return client.sso.get_authorization_url(**kwargs)


def exchange_code(code: str) -> Dict[str, Any]:
    client = get_workos_client()
    result = client.sso.get_profile_and_token(code=code)
    profile = result.profile
    full_name = profile.name
    if not full_name:
        parts = [p for p in (profile.first_name, profile.last_name) if p]
        full_name = " ".join(parts) or None
    oauth = getattr(result, "oauth_tokens", None)
    return {
        "access_token": result.access_token,
        "profile": {
            "id": profile.id,
            "idp_id": profile.idp_id,
            "email": profile.email,
            "name": full_name,
            "organization_id": profile.organization_id,
            "connection_id": profile.connection_id,
            "connection_type": str(profile.connection_type) if profile.connection_type else None,
            "raw_attributes": profile.raw_attributes or {},
        },
        "oauth_tokens": {
            "access_token": getattr(oauth, "access_token", None) if oauth else None,
            "refresh_token": getattr(oauth, "refresh_token", None) if oauth else None,
            "scopes": list(getattr(oauth, "scopes", None) or []) if oauth else [],
        },
    }
