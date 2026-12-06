import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

@dataclass(frozen=True)
class IssuedSession:
    token: str
    digest: str
    expires_at: datetime

def token_digest(token: str) -> str:
    if not isinstance(token,str) or not 40 <= len(token) <= 128 or not token.isascii():
        raise ValueError("Invalid session token")
    return hashlib.sha256(token.encode("ascii")).hexdigest()

def issue_session(now: datetime, *, lifetime_seconds: int = 900) -> IssuedSession:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required")
    if not 60 <= lifetime_seconds <= 3600:
        raise ValueError("Invalid session lifetime")
    token=secrets.token_urlsafe(32)
    return IssuedSession(token,token_digest(token),now.astimezone(timezone.utc)+timedelta(seconds=lifetime_seconds))

def is_session_active(expires_at: datetime, now: datetime, *, revoked: bool) -> bool:
    if expires_at.utcoffset() is None or now.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required")
    return not revoked and now < expires_at
