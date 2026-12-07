from datetime import datetime,timezone
from unittest.mock import MagicMock
from uuid import uuid4
from app.session_tokens import issue_session
from app.session_repository import store_session, resolve_session, revoke_session
from app.authorization import Role

def test_store_digest_only():
    c=MagicMock()
    now=datetime.now(timezone.utc)
    s=issue_session(now)
    store_session(c,s,uuid4(),uuid4(),now)
    assert c.execute.call_args.args[1][0]==s.digest
    assert s.token not in c.execute.call_args.args[1]

def test_resolve():
    c=MagicMock()
    uid,tid=uuid4(),uuid4()
    c.fetchone.return_value=(uid,tid,'viewer')
    s=issue_session(datetime.now(timezone.utc))
    m=resolve_session(c,s.token)
    assert m.tenant_id==tid and m.user_id==uid and m.role==Role.VIEWER
    assert c.execute.call_args.args[1]==(s.digest,)

def test_invalid_token():
    c=MagicMock()
    assert resolve_session(c,'bad') is None
    c.execute.assert_not_called()

def test_missing_session():
    c=MagicMock()
    c.fetchone.return_value=None
    assert resolve_session(c,issue_session(datetime.now(timezone.utc)).token) is None

def test_revoke():
    c=MagicMock()
    c.rowcount=1
    s=issue_session(datetime.now(timezone.utc))
    assert revoke_session(c,s.token)
    assert c.execute.call_args.args[1]==(s.digest,)
