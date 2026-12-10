from contextlib import contextmanager
from unittest.mock import MagicMock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app import readiness as module

def test_readiness(monkeypatch):
    app=FastAPI()
    app.include_router(module.router)
    monkeypatch.setenv("AGRI_ENABLE_CONNECTED_API","1")
    conn=MagicMock()
    conn.cursor.return_value.__enter__.return_value.fetchone.return_value=(1,)
    calls=[]
    @contextmanager
    def connect(kind):
        calls.append(kind)
        yield conn
    monkeypatch.setattr(module,"connection",connect)
    with TestClient(app) as client:
        assert client.get("/api/ready").json()=={"status":"ready"}
        assert calls==["auth","runtime"]
        @contextmanager
        def unavailable(kind):
            raise RuntimeError("private connection details")
            yield
        monkeypatch.setattr(module,"connection",unavailable)
        r=client.get("/api/ready")
        assert r.status_code==503
        assert "private" not in r.text
