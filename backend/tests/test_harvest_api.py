from fastapi import FastAPI
from fastapi.testclient import TestClient
from uuid import uuid4
from app.harvest_api import router
from app.connected_api import member
from app.authorization import Membership,Role

def test_missing_token_and_viewer():
    app=FastAPI()
    app.include_router(router)
    with TestClient(app) as c:
        assert c.get("/api/v1/harvests").status_code==401
        app.dependency_overrides[member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
        assert c.post("/api/v1/harvests",json={"plot_id":str(uuid4()),"crop":"Riz","harvested_on":"2026-12-07","quantity_kg":"2.5"}).status_code==403
