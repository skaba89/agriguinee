from fastapi import FastAPI
from fastapi.testclient import TestClient
from uuid import uuid4
from app.plot_api import router
from app.connected_api import member
from app.authorization import Membership,Role

def test_missing_token_and_viewer():
    app=FastAPI()
    app.include_router(router)
    with TestClient(app) as c:
        assert c.get("/api/v1/plots").status_code==401
        app.dependency_overrides[member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
        assert c.post("/api/v1/plots",json={"farm_id":str(uuid4()),"name":"Test","geometry":{"type":"Polygon","coordinates":[]}}).status_code==403
