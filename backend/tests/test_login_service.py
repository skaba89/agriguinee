from datetime import datetime,timezone
from unittest.mock import MagicMock
from uuid import uuid4
from app.passwords import hash_password
from app.login_service import authenticate

def test_login_issues_digest():
    c=MagicMock()
    uid,tid=uuid4(),uuid4()
    password="valid password 123"
    c.fetchone.return_value=(uid,hash_password(password))
    result=authenticate(c," USER@example.org ",password,tid,datetime.now(timezone.utc))
    assert result is not None
    assert c.execute.call_args_list[0].args[1]==("user@example.org",tid)
    assert c.execute.call_args_list[1].args[1][0]==result.digest

def test_invalid_credentials_do_not_issue():
    c=MagicMock()
    c.fetchone.return_value=None
    assert authenticate(c,"user@example.org","valid password 123",uuid4(),datetime.now(timezone.utc)) is None
    assert c.execute.call_count==1

def test_wrong_password():
    c=MagicMock()
    c.fetchone.return_value=(uuid4(),hash_password("valid password 123"))
    assert authenticate(c,"user@example.org","wrong password 123",uuid4(),datetime.now(timezone.utc)) is None
    assert c.execute.call_count==1
