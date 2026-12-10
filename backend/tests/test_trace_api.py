from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.trace_api import router
from app.connected_api import member
from app.authorization import Membership,Role

def test_auth_and_viewer():
    app=FastAPI()
    app.include_router(router)
    with TestClient(app) as c:
        assert c.get("/api/v1/trace/batches").status_code==401
        app.dependency_overrides[member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
        assert c.post("/api/v1/trace/batches",json={"harvest_id":str(uuid4())}).status_code==403
