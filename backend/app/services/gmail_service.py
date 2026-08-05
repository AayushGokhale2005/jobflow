
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Optional
from uuid import UUID
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.enums import ApplicationStatus, EmailCategory
from app.core.security import decrypt_token, encrypt_token
from app.integrations.email.classifier import classify_email
from app.integrations.email.gmail import GmailClient, decode_body, header_value
from app.models import Application, ApplicationTimeline, EmailMessage, GmailCredential, Notification

CATEGORY_TO_STATUS = {
    EmailCategory.CONFIRMATION.value: ApplicationStatus.APPLIED.value,
    EmailCategory.INTERVIEW.value: ApplicationStatus.INTERVIEW.value,
    EmailCategory.ASSESSMENT.value: ApplicationStatus.ONLINE_ASSESSMENT.value,
    EmailCategory.REJECTION.value: ApplicationStatus.REJECTED.value,
    EmailCategory.OFFER.value: ApplicationStatus.OFFER.value,
}

async def connect_url(user_id: UUID, state: Optional[str] = None) -> str:
    return GmailClient.authorization_url(state=state or str(user_id))

async def connection_status(db: AsyncSession, user_id: UUID) -> dict:
    result = await db.execute(
        select(GmailCredential).where(GmailCredential.user_id == user_id, GmailCredential.is_active.is_(True))
    )
    cred = result.scalar_one_or_none()
    return {
        "connected": bool(cred),
        "email": cred.email_address if cred else None,
    }

async def handle_oauth_callback(db: AsyncSession, user_id: UUID, code: str) -> GmailCredential:
    tokens = await GmailClient.exchange_code(code)
    access = tokens["access_token"]
    refresh = tokens.get("refresh_token")
    expires_in = int(tokens.get("expires_in", 3600))
    client = GmailClient(access_token=access, refresh_token=refresh,
                         token_expires_at=datetime.now(timezone.utc) + timedelta(seconds=expires_in))
    email_address = await client.get_profile_email()
    result = await db.execute(select(GmailCredential).where(GmailCredential.user_id == user_id))
    cred = result.scalar_one_or_none()
    if not cred:
        cred = GmailCredential(user_id=user_id, email_address=email_address, access_token_encrypted="")
        db.add(cred)
    cred.email_address = email_address
    cred.access_token_encrypted = encrypt_token(access)
    if refresh:
        cred.refresh_token_encrypted = encrypt_token(refresh)
    cred.token_expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
    cred.is_active = True
    await db.flush()
    return cred

def _client_from_cred(cred: GmailCredential) -> GmailClient:
    return GmailClient(
        access_token=decrypt_token(cred.access_token_encrypted),
        refresh_token=decrypt_token(cred.refresh_token_encrypted) if cred.refresh_token_encrypted else None,
        token_expires_at=cred.token_expires_at,
    )

async def sync_emails(db: AsyncSession, user_id: UUID, max_results: int = 40) -> int:
    result = await db.execute(select(GmailCredential).where(GmailCredential.user_id == user_id, GmailCredential.is_active.is_(True)))
    cred = result.scalar_one_or_none()
    if not cred:
        raise HTTPException(400, "Gmail is not connected")
    client = _client_from_cred(cred)
    messages = await client.list_messages(query="newer_than:45d (application OR interview OR offer OR assessment OR hiring)", max_results=max_results)
    synced = 0
    for meta in messages:
        mid = meta["id"]
        exists = await db.execute(select(EmailMessage.id).where(EmailMessage.user_id == user_id, EmailMessage.gmail_message_id == mid))
        if exists.scalar_one_or_none():
            continue
        raw = await client.get_message(mid)
        payload = raw.get("payload") or {}
        subject = header_value(payload, "Subject") or "(no subject)"
        sender = header_value(payload, "From") or ""
        to = header_value(payload, "To") or ""
        date_hdr = header_value(payload, "Date")
        try:
            received_at = parsedate_to_datetime(date_hdr) if date_hdr else datetime.now(timezone.utc)
            if received_at.tzinfo is None:
                received_at = received_at.replace(tzinfo=timezone.utc)
        except Exception:
            received_at = datetime.now(timezone.utc)
        body_text, body_html = decode_body(payload)
        category, confidence = classify_email(subject, body_text or raw.get("snippet") or "")
        email = EmailMessage(
            user_id=user_id,
            gmail_message_id=mid,
            gmail_thread_id=raw.get("threadId"),
            subject=subject[:1000],
            sender=sender[:500],
            recipients=[to] if to else [],
            snippet=raw.get("snippet"),
            body_text=body_text[:20000] if body_text else None,
            body_html=body_html[:50000] if body_html else None,
            category=category,
            classification_confidence=confidence,
            received_at=received_at,
            labels=raw.get("labelIds") or [],
        )
        # try match application by company name in subject/sender
        apps = (await db.execute(select(Application).where(Application.user_id == user_id))).scalars().all()
        hay = f"{subject} {sender}".lower()
        for app in apps:
            if app.company_name and app.company_name.lower() in hay:
                email.application_id = app.id
                new_status = CATEGORY_TO_STATUS.get(category)
                if new_status and app.status != new_status and app.status not in {ApplicationStatus.ACCEPTED.value, ApplicationStatus.WITHDRAWN.value}:
                    old = app.status
                    app.status = new_status
                    db.add(ApplicationTimeline(
                        application_id=app.id, from_status=old, to_status=new_status,
                        source="email", note=f"Auto-updated from email: {subject[:120]}",
                    ))
                    db.add(Notification(
                        user_id=user_id,
                        type="interview_invitation" if category == EmailCategory.INTERVIEW.value else "system",
                        title=f"Email classified as {category}",
                        body=subject,
                        link="/emails",
                        metadata_json={"email_id": mid, "application_id": str(app.id)},
                    ))
                break
        db.add(email)
        synced += 1
    # persist refreshed tokens
    cred.access_token_encrypted = encrypt_token(client.access_token)
    cred.token_expires_at = client.token_expires_at
    cred.last_sync_at = datetime.now(timezone.utc)
    await db.flush()
    return synced
