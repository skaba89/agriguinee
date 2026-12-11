from datetime import date
from decimal import Decimal
from contextlib import contextmanager
from unittest.mock import MagicMock
from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app import crop_analytics as mod
from app.authorization import Membership,Role

def test_crop_report(monkeypatch):
    app=FastAPI()
    app.include_router(mod.router)
    m=Membership(uuid4(),uuid4(),Role.VIEWER,True)
    cursor=MagicMock()
    cursor.fetchall.return_value=[("Riz",2,Decimal("100.125"))]
    @contextmanager
    def connect(kind):yield object()
    @contextmanager
    def tx(conn,member,tenant):
        assert tenant==m.tenant_id
        yield cursor
    monkeypatch.setattr(mod,"connection",connect)
    monkeypatch.setattr(mod,"tenant_transaction",tx)
    with TestClient(app) as c:
        path="/api/v1/analytics/crops?start=2026-01-01&end=2026-12-11"
        assert c.get(path).status_code==401
        app.dependency_overrides[mod.member]=lambda:m
        assert c.get(path).json()==[{"crop":"Riz","harvest_count":2,"quantity_kg":"100.125"}]
        assert cursor.execute.call_args.args[1]==(m.tenant_id,date(2026,1,1),date(2026,12,11))
        assert c.get("/api/v1/analytics/crops?start=2026-12-11&end=2026-01-01").status_code==422
