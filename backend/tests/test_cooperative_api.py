from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.cooperative_api import router
from app.connected_api import member
from app.authorization import Membership,Role

def test_access():
    app=FastAPI()
    app.include_router(router)
    with TestClient(app) as c:
        assert c.get("/api/v1/cooperatives").status_code==401
        assert c.get("/api/v1/herds").status_code==401
        app.dependency_overrides[member]=lambda:Membership(uuid4(),uuid4(),Role.VIEWER,True)
        assert c.post("/api/v1/cooperatives",json={"name":"Test","locality":"Kindia"}).status_code==403
        assert c.post("/api/v1/herds",json={"farm_id":str(uuid4()),"species":"Bovin","animal_count":3}).status_code==403
        assert c.post("/api/v1/cooperatives/"+str(uuid4())+"/members",json={"producer_id":str(uuid4())}).status_code==403
