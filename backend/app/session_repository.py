from datetime import datetime
from uuid import UUID
from app.authorization import Membership, Role
from app.session_tokens import IssuedSession, token_digest

def store_session(cursor, session: IssuedSession, user_id: UUID, tenant_id: UUID, issued_at: datetime):
    cursor.execute(
        "INSERT INTO agri.sessions (token_digest,user_id,tenant_id,issued_at,expires_at) VALUES (%s,%s,%s,%s,%s)",
        (session.digest,user_id,tenant_id,issued_at,session.expires_at),
    )

def resolve_session(cursor, token: str):
    try:
        digest=token_digest(token)
    except ValueError:
        return None
    cursor.execute(
        "SELECT m.user_id,m.tenant_id,m.role FROM agri.sessions s JOIN agri.memberships m ON (m.user_id,m.tenant_id)=(s.user_id,s.tenant_id) JOIN agri.users u ON u.id=m.user_id WHERE s.token_digest=%s AND s.revoked_at IS NULL AND s.expires_at>now() AND m.active AND u.active",
        (digest,),
    )
    row=cursor.fetchone()
    if row is None:
        return None
    return Membership(row[0],row[1],Role(row[2]),True)

def revoke_session(cursor, token: str):
    digest=token_digest(token)
    cursor.execute("UPDATE agri.sessions SET revoked_at=now() WHERE token_digest=%s AND revoked_at IS NULL",(digest,))
    return cursor.rowcount == 1
