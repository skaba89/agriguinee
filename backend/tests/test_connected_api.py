from fastapi.testclient import TestClient
from fastapi import FastAPI
from app.connected_api import router
app=FastAPI()
app.include_router(router)
from app.connected_api import member
from app.authorization import Membership,Role
from uuid import uuid4

def test_missing_bearer():
    with TestClient(app) as c:
        for path in ("/auth/me","/producers","/farms"):
            assert c.get("/api/v1"+path).status_code==401

def test_viewer_cannot_write():
    app.dependency_overrides[member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
    try:
        with TestClient(app) as c:
            assert c.post("/api/v1/producers",json={"name":"Test"}).status_code==403
            assert c.post("/api/v1/farms",json={"name":"Test","locality":"Kindia","producer_id":str(uuid4()),"area_hectares":2}).status_code==403
    finally:
        app.dependency_overrides.clear()
