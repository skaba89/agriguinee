from datetime import datetime
from uuid import UUID
from app.passwords import verify_password
from app.session_tokens import issue_session
from app.session_repository import store_session

# Fixed dummy salt and digest: used only to equalize unknown-account verification work.
DUMMY_HASH = "pbkdf2_sha256$600000$" + "00"*16 + "$" + "00"*32

def authenticate(cursor, email: str, password: str, tenant_id: UUID, now: datetime):
    if not 12 <= len(password) <= 128 or not 3 <= len(email.strip()) <= 254:
        return None
    cursor.execute(
        "SELECT u.id,u.password_hash FROM agri.users u JOIN agri.memberships m ON m.user_id=u.id WHERE u.email=%s AND m.tenant_id=%s AND u.active AND m.active",
        (email.strip().lower(),tenant_id),
    )
    row=cursor.fetchone()
    valid=verify_password(password,row[1] if row else DUMMY_HASH)
    if row is None or not valid:
        return None
    session=issue_session(now)
    store_session(cursor,session,row[0],tenant_id,now)
    return session
