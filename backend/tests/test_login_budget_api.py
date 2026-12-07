from contextlib import contextmanager
from unittest.mock import MagicMock
from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app import connected_api as api

def test_budget_denies_before_password_check(monkeypatch):
    conn=MagicMock()
    @contextmanager
    def connection(kind):
        yield conn
    monkeypatch.setattr(api,"connection",connection)
    monkeypatch.setattr(api,"reserve_attempt",lambda *args:False)
    auth=MagicMock()
    monkeypatch.setattr(api,"authenticate",auth)
    app=FastAPI()
    app.include_router(api.router)
    with TestClient(app) as c:
        r=c.post("/api/v1/auth/login",json={"email":"user@example.test","password":"valid password 123","tenant_id":str(uuid4())})
        assert r.status_code==429
        assert r.headers["Retry-After"]=="600"
    auth.assert_not_called()
