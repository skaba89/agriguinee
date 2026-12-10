from fastapi import FastAPI
from fastapi.testclient import TestClient
from contextlib import contextmanager
from unittest.mock import MagicMock
from uuid import uuid4
from decimal import Decimal
from app import indicator_api as api
from app.authorization import Membership,Role

def test_indicators(monkeypatch):
    app=FastAPI()
    app.include_router(api.router)
    with TestClient(app) as c:
        assert c.get("/api/v1/indicators").status_code==401
        m=Membership(uuid4(),uuid4(),Role.VIEWER,True)
        app.dependency_overrides[api.member]=lambda:m
        cursor=MagicMock()
        cursor.fetchone.return_value=(1,2,3,4,5,Decimal("12.5"),Decimal("100.125"))
        @contextmanager
        def connection(kind):
            yield object()
        @contextmanager
        def transaction(conn,membership,tenant):
            assert tenant==m.tenant_id
            yield cursor
        monkeypatch.setattr(api,"connection",connection)
        monkeypatch.setattr(api,"tenant_transaction",transaction)
        r=c.get("/api/v1/indicators")
        assert r.status_code==200
        assert r.json()["recorded_harvest_kg"]=="100.125"
        assert cursor.execute.call_args.args[1]==(m.tenant_id,)*7
