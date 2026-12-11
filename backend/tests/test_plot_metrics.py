from contextlib import contextmanager
from unittest.mock import MagicMock
from uuid import uuid4
from app import plot_metrics as mod
from app.authorization import Membership,Role
from fastapi import HTTPException
import pytest

def test_scoped_metrics(monkeypatch):
    m=Membership(uuid4(),uuid4(),Role.VIEWER,True)
    key=uuid4()
    cursor=MagicMock()
    cursor.fetchone.return_value=(1.25,440,{"type":"Point","coordinates":[-13,9]})
    @contextmanager
    def connect(kind):yield object()
    @contextmanager
    def tx(conn,member,tenant):
        assert tenant==m.tenant_id
        yield cursor
    monkeypatch.setattr(mod,"connection",connect)
    monkeypatch.setattr(mod,"tenant_transaction",tx)
    assert mod.plot_metrics(m,key)["area_hectares"]==1.25
    assert cursor.execute.call_args.args[1]==(m.tenant_id,key)
    cursor.fetchone.return_value=None
    with pytest.raises(HTTPException) as e:mod.plot_metrics(m,key)
    assert e.value.status_code==404
