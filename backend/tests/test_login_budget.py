from unittest.mock import MagicMock
from uuid import uuid4
from app.login_budget import account_key,reserve_attempt

def test_key_normalized():
    t=uuid4()
    assert account_key(t," A@EXAMPLE.TEST ")==account_key(t,"a@example.test")
    assert account_key(t,"a@example.test")!=account_key(uuid4(),"a@example.test")

def test_budget():
    c=MagicMock()
    c.fetchone.return_value=(5,)
    assert reserve_attempt(c,uuid4(),"a@example.test")
    c.fetchone.return_value=(6,)
    assert not reserve_attempt(c,uuid4(),"a@example.test")
