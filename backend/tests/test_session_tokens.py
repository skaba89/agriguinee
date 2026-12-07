from datetime import datetime,timedelta,timezone
import pytest
from app.session_tokens import issue_session,token_digest,is_session_active

def test_tokens():
    now=datetime(2026,12,6,tzinfo=timezone.utc)
    a,b=issue_session(now),issue_session(now)
    assert a.token!=b.token and a.digest!=a.token
    assert token_digest(a.token)==a.digest
    assert is_session_active(a.expires_at,now,revoked=False)
    assert not is_session_active(a.expires_at,now,revoked=True)
    assert not is_session_active(a.expires_at,a.expires_at,revoked=False)

@pytest.mark.parametrize("seconds",[0,59,3601])
def test_bad_lifetime(seconds):
    with pytest.raises(ValueError):
        issue_session(datetime.now(timezone.utc),lifetime_seconds=seconds)

def test_naive_timestamp():
    with pytest.raises(ValueError):
        issue_session(datetime(2026,12,6))
